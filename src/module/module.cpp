// The module inside MSFS: reads airports, creates objects and removes them. It only does what the panel asks. Who reads the notices and decides is the panel.
// What they say to each other is at the top of src/panel/module.ts.
#ifdef WITH_MSFS_SDK
#include <MSFS/MSFS.h>
#include <MSFS/MSFS_WindowsTypes.h>
#include <MSFS/MSFS_CommBus.h>
#include <SimConnect.h>
#else
#include "msfs.h"
#endif
#include <algorithm>
#include <cmath>
#include <cstddef>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

// The header of the SDK has to agree with ours.
static_assert(sizeof(HANDLE) == 8 && sizeof(DWORD) == 4);
static_assert(offsetof(SIMCONNECT_RECV_FACILITY_DATA, ItemIndex) == 32 && offsetof(SIMCONNECT_RECV_FACILITY_DATA, Data) == 40);
static_assert(offsetof(SIMCONNECT_RECV_SIMOBJECT_DATA, dwData) == 40);
static_assert(offsetof(SIMCONNECT_RECV_FACILITIES_LIST, dwOutOf) == 24);
static_assert(offsetof(SIMCONNECT_DATA_INITPOSITION, OnGround) == 48 && sizeof(SIMCONNECT_DATA_INITPOSITION) == 56);

namespace {
constexpr char ASK[] = "OpenNOTAM.Ask", ANSWER[] = "OpenNOTAM.Answer";
enum Event : DWORD { FRAME, PAUSED_FRAME, SECOND, FLIGHT_LOADED, SIM_START, OBJECT_REMOVED };
constexpr DWORD DEFINITION = 1, AIRCRAFT = 2; // of an airport, and of where the aircraft is, which is also the number of that request

// The same as BLOCKS in src/shared/facility.ts. MSFS packs the reply in the order it was asked.
enum Type { F64, F32, I32, U32, S32 };
constexpr int BYTES[] = {8, 4, 4, 4, 32};
struct Field { const char *name; Type type; };
struct Block { const char *name; DWORD id; Field fields[10]; };
constexpr Block BLOCKS[] = {
  {"AIRPORT", SIMCONNECT_FACILITY_DATA_AIRPORT, {{"LATITUDE", F64}, {"LONGITUDE", F64}, {"ALTITUDE", F64}, {"NAME", S32}}},
  {"RUNWAY", SIMCONNECT_FACILITY_DATA_RUNWAY, {{"LATITUDE", F64}, {"LONGITUDE", F64}, {"ALTITUDE", F64}, {"HEADING", F32}, {"LENGTH", F32}, {"WIDTH", F32},
    {"PRIMARY_NUMBER", I32}, {"PRIMARY_DESIGNATOR", I32}, {"SECONDARY_NUMBER", I32}, {"SECONDARY_DESIGNATOR", I32}}},
  {"TAXI_POINT", SIMCONNECT_FACILITY_DATA_TAXI_POINT, {{"BIAS_X", F32}, {"BIAS_Z", F32}}},
  {"TAXI_PARKING", SIMCONNECT_FACILITY_DATA_TAXI_PARKING, {{"TYPE", I32}, {"NAME", I32}, {"SUFFIX", I32}, {"NUMBER", U32}, {"HEADING", F32}, {"RADIUS", F32}, {"BIAS_X", F32}, {"BIAS_Z", F32}}},
  {"TAXI_PATH", SIMCONNECT_FACILITY_DATA_TAXI_PATH, {{"TYPE", I32}, {"WIDTH", F32}, {"START", I32}, {"END", I32}, {"NAME_INDEX", U32}}},
  {"TAXI_NAME", SIMCONNECT_FACILITY_DATA_TAXI_NAME, {{"NAME", S32}}},
};
constexpr int COUNT = sizeof(BLOCKS) / sizeof(Block);

/** Apart from std::string, which comes already compiled, for newer machines than the one of the simulator. */
struct Letters : std::char_traits<char> {};
using Text = std::basic_string<char, Letters>;

struct Ask { int id = 0; Text what, icao, title; double lat = 0, lon = 0, heading = 0; DWORD object = 0; };
/** Something asked of the simulator. unwanted: nobody waits for it any more, so an object that still comes goes away. */
struct Waiting { int ask; DWORD request, packet; int seconds = 0; bool unwanted = false; std::vector<Text> rows[COUNT] = {}; };

/** An airport around the aircraft, and how far away it is. */
struct Near { Text icao; double far; };

struct Module {
  HANDLE sim = 0;
  bool open = false, loading = false;
  int flight = 1;
  DWORD request = 10;
  /** Where the aircraft is, in degrees, and how late it is in the flight: seconds of the day, UTC. */
  double lat = 0, lon = 0, zulu = 0;
  bool known = false;
  std::vector<Waiting> airports, creating, lists;
  std::vector<Near> near; // of the list that is coming
  std::vector<DWORD> objects, gone; // gone: what the simulator took away by itself, until the panel hears of it
  Text out;
};
Module *m = nullptr;

// Numbers are read and written here because the ones of the C library bring files and the console with them.

/** With up to ten decimals, which is far less than a millimetre even in degrees. */
Text number(double value) {
  if (!(std::fabs(value) < 1e15)) return "0";
  auto whole = static_cast<std::uint64_t>(std::fabs(value)), part = static_cast<std::uint64_t>((std::fabs(value) - static_cast<double>(whole)) * 1e10 + 0.5);
  if (part == 10000000000) { part = 0; whole++; }
  Text text;
  for (int i = 0; i < 10; i++, part /= 10) if (part % 10 || !text.empty()) text += static_cast<char>('0' + part % 10); // zeros at the end say nothing
  if (!text.empty()) text += '.';
  do text += static_cast<char>('0' + whole % 10); while (whole /= 10);
  if (value < 0 && text != "0") text += '-';
  std::reverse(text.begin(), text.end());
  return text;
}

double toNumber(const Text &text) {
  const char *at = text.c_str();
  const bool minus = *at == '-';
  double value = 0;
  int power = 0;
  for (at += minus; *at >= '0' && *at <= '9'; at++) value = value * 10 + (*at - '0');
  if (*at == '.') for (at++; *at >= '0' && *at <= '9'; at++, power--) value = value * 10 + (*at - '0');
  if (*at == 'e' || *at == 'E') power += std::atoi(at + 1);
  return (minus ? -value : value) * std::pow(10, power);
}

/** A name of the simulator in quotes, always as valid UTF-8: the field may cut a letter in half, and old sceneries use Latin-1. */
Text quoted(const char *from, int size) {
  const auto *at = reinterpret_cast<const unsigned char *>(from), *end = at + size;
  Text text = "\"";
  for (; at < end && *at; at++) {
    if (*at == '"' || *at == '\\') text += '\\';
    if (*at >= 32 && *at < 127) text += static_cast<char>(*at);
    if (*at < 128) continue;
    const int more = *at >= 0xF0 ? 3 : *at >= 0xE0 ? 2 : 1;
    int good = 0;
    while (good < more && at + good + 1 < end && (at[good + 1] & 0xC0) == 0x80) good++;
    if (*at >= 0xC2 && *at < 0xF5 && good == more) { text.append(reinterpret_cast<const char *>(at), more + 1); at += more; }
    else if (at + good + 1 >= end) break;
    else { text += static_cast<char>(0xC0 | *at >> 6); text += static_cast<char>(0x80 | (*at & 0x3F)); }
  }
  return text + '"';
}

// --- To the panel. One message in each frame, with everything there is to say: of several in a row, some get lost.

void say(int id, const Text &what) {
  m->out += (m->out.empty() ? "[{\"id\":" : ",{\"id\":") + number(id) + "," + what + "}";
}
void fail(int id, const Text &why) { say(id, "\"error\":\"" + why + "\""); }
void send() {
  if (m->out.empty()) return;
  m->out += ']';
  fsCommBusCall(ANSWER, m->out.c_str(), m->out.size() + 1, FsCommBusBroadcast_JS);
  m->out.clear();
}

// --- From the panel: a list of flat objects.

struct Reader {
  const char *at, *end;
  char peek() { while (at < end && std::strchr(" \t\r\n", *at) && *at) at++; return at < end ? *at : 0; }
  bool take(char c) { if (peek() != c) return false; at++; return true; }
  bool text(Text &into) {
    into.clear();
    if (!take('"')) return false;
    for (; at < end && *at != '"'; at++) { if (*at == '\\' && ++at == end) return false; into += *at; }
    return at++ < end;
  }
  /** What is not text stays as it is written. */
  bool value(Text &into) {
    if (peek() == '"') return text(into);
    into.clear();
    while (at < end && !std::strchr(",]} \t\r\n", *at)) into += *at++;
    return !into.empty();
  }
  bool ask(Ask &a) {
    Text key, value_;
    if (!take('{')) return false;
    do {
      if (!text(key) || !take(':') || !value(value_)) return false;
      const double n = toNumber(value_);
      if (key == "id") a.id = static_cast<int>(n);
      else if (key == "ask") a.what = value_;
      else if (key == "icao") a.icao = value_;
      else if (key == "title") a.title = value_;
      else if (key == "lat") a.lat = n;
      else if (key == "lon") a.lon = n;
      else if (key == "heading") a.heading = n;
      else if (key == "object") a.object = static_cast<DWORD>(n);
    } while (take(','));
    return take('}');
  }
};

DWORD packet() {
  DWORD id = 0;
  SimConnect_GetLastSentPacketID(m->sim, &id);
  return id;
}

void clear() {
  for (const DWORD object : m->objects) SimConnect_AIRemoveObject(m->sim, object, m->request++);
  m->objects.clear();
  m->gone.clear();
  for (Waiting &w : m->creating) {
    if (!w.unwanted) fail(w.ask, "CLEARED");
    w.unwanted = true;
  }
}

/** The simulator may have taken everything away. The panel sees another number and starts again. */
void newFlight() {
  clear();
  m->known = false;
  m->flight++;
}

void obey(const Ask &a) {
  if (!m->open) return fail(a.id, "NO_SIMCONNECT");
  if (a.what == "hello") {
    Text answer = "\"flight\":" + number(m->flight);
    if (m->known) answer += ",\"at\":[" + number(m->lat) + "," + number(m->lon) + "," + number(m->zulu) + "]";
    for (size_t i = 0; i < m->gone.size(); i++) answer += (i ? "," : ",\"gone\":[") + number(m->gone[i]);
    if (!m->gone.empty()) answer += ']';
    m->gone.clear();
    return say(a.id, answer);
  }
  if (a.what == "airport") {
    const DWORD request = m->request++;
    if (!SUCCEEDED(SimConnect_RequestFacilityData(m->sim, DEFINITION, request, a.icao.c_str()))) return fail(a.id, "REQUEST_FAILED");
    m->airports.push_back({a.id, request, packet()});
  } else if (a.what == "near") {
    const DWORD request = m->request++;
    if (!SUCCEEDED(SimConnect_RequestFacilitiesList_EX1(m->sim, SIMCONNECT_FACILITY_LIST_TYPE_AIRPORT, request))) return fail(a.id, "REQUEST_FAILED");
    m->near.clear();
    m->lists.push_back({a.id, request, packet()});
  } else if (a.what == "place") {
    SIMCONNECT_DATA_INITPOSITION at = {};
    at.Latitude = a.lat;
    at.Longitude = a.lon;
    at.Heading = a.heading;
    at.OnGround = 1;
    const DWORD request = m->request++;
    if (!SUCCEEDED(SimConnect_AICreateSimulatedObject(m->sim, a.title.c_str(), at, request))) return fail(a.id, "CREATE_OBJECT_FAILED");
    m->creating.push_back({a.id, request, packet()});
  } else if (a.what == "remove") {
    const auto own = std::find(m->objects.begin(), m->objects.end(), a.object);
    if (own == m->objects.end()) return; // the simulator took it away before
    m->objects.erase(own);
    SimConnect_AIRemoveObject(m->sim, a.object, m->request++);
  } else if (a.what == "clear") clear();
  else fail(a.id, "UNKNOWN_ASK");
}

void hearPanel(const char *text, unsigned int size, void *) {
  // A copy with an end: numbers are read up to where they stop.
  const Text copy(text, strnlen(text, size));
  Reader r{copy.data(), copy.data() + copy.size()};
  if (!r.take('[')) return;
  do {
    Ask a;
    if (!r.ask(a)) return;
    obey(a);
  } while (r.take(','));
}

// --- From the simulator.

template <class Match> std::vector<Waiting>::iterator find(std::vector<Waiting> &list, Match match) { return std::find_if(list.begin(), list.end(), match); }

void keepRow(const SIMCONNECT_RECV_FACILITY_DATA &data) {
  const auto w = find(m->airports, [&](const Waiting &x) { return x.request == data.UserRequestId; });
  if (w == m->airports.end()) return;
  for (int b = 0; b < COUNT; b++) {
    if (BLOCKS[b].id != static_cast<DWORD>(data.Type)) continue;
    Text row = "[";
    const char *at = reinterpret_cast<const char *>(&data.Data), *end = reinterpret_cast<const char *>(&data) + data.dwSize;
    for (const Field &f : BLOCKS[b].fields) {
      if (!f.name || at + BYTES[f.type] > end) break;
      if (row.size() > 1) row += ',';
      double f64; float f32; std::int32_t i32; std::uint32_t u32;
      switch (f.type) {
        case F64: std::memcpy(&f64, at, 8); row += number(f64); break;
        case F32: std::memcpy(&f32, at, 4); row += number(f32); break;
        case I32: std::memcpy(&i32, at, 4); row += number(i32); break;
        case U32: std::memcpy(&u32, at, 4); row += number(u32); break;
        case S32: row += quoted(at, 32); break;
      }
      at += BYTES[f.type];
    }
    // The others point at these by index, so the position in the list is what counts.
    std::vector<Text> &rows = w->rows[b];
    const size_t index = data.IsListItem ? data.ItemIndex : rows.size();
    if (index > 65535) return;
    if (rows.size() <= index) rows.resize(index + 1, "[]");
    rows[index] = row + "]";
  }
}

void endAirport(DWORD request) {
  const auto w = find(m->airports, [&](const Waiting &x) { return x.request == request; });
  if (w == m->airports.end()) return;
  Text all;
  for (int b = 0; b < COUNT && !w->rows[0].empty(); b++) {
    all += Text(b ? "," : "{") + "\"" + BLOCKS[b].name + "\":[";
    for (size_t i = 0; i < w->rows[b].size(); i++) all += (i ? "," : "") + w->rows[b][i];
    all += ']';
  }
  say(w->ask, "\"airport\":" + (all.empty() ? "null" : all + "}"));
  m->airports.erase(w);
}

/** The five airports closest to the aircraft, and no more than 10 km away, out of all that the simulator has in memory. They come in several packets. */
void keepNear(const SIMCONNECT_RECV_FACILITIES_LIST &list) {
  const auto w = find(m->lists, [&](const Waiting &x) { return x.request == list.dwRequestID; });
  if (w == m->lists.end()) return;
  // Each one starts with its name and ends with where it is, whatever a version of the SDK has in between.
  constexpr size_t FIRST = sizeof(SIMCONNECT_RECV_FACILITIES_LIST), PLACE = 24;
  const size_t each = list.dwArraySize && list.dwSize > FIRST ? (list.dwSize - FIRST) / list.dwArraySize : 0;
  const char *at = reinterpret_cast<const char *>(&list) + FIRST;
  for (DWORD i = 0; i < list.dwArraySize && each >= PLACE + 5 && m->known; i++, at += each) {
    double place[2];
    std::memcpy(place, at + each - PLACE, sizeof place);
    const double north = place[0] - m->lat, aside = std::fabs(place[1] - m->lon), east = (aside > 180 ? 360 - aside : aside) * std::cos(m->lat * 0.017453292519943295), far = north * north + east * east;
    if (!(far < 0.0081) || !at[0]) continue; // in degrees of latitude, squared
    const Near one{Text(at, strnlen(at, 5)), far};
    m->near.insert(std::find_if(m->near.begin(), m->near.end(), [&](const Near &n) { return n.far > far; }), one);
    if (m->near.size() > 5) m->near.pop_back();
  }
  if (list.dwEntryNumber + 1 < list.dwOutOf) return;
  Text all = "\"near\":[";
  for (size_t i = 0; i < m->near.size(); i++) all += (i ? "," : "") + quoted(m->near[i].icao.c_str(), m->near[i].icao.size());
  say(w->ask, all + "]");
  m->lists.erase(w);
}

void created(DWORD request, DWORD object) {
  const auto w = find(m->creating, [&](const Waiting &x) { return x.request == request; });
  if (w == m->creating.end() || w->unwanted) SimConnect_AIRemoveObject(m->sim, object, m->request++);
  else {
    m->objects.push_back(object);
    say(w->ask, "\"object\":" + number(object));
  }
  if (w != m->creating.end()) m->creating.erase(w);
}

/** The exception names the packet that caused it, not the request. */
void refused(DWORD packet, DWORD exception) {
  const Text why = exception == SIMCONNECT_EXCEPTION_CREATE_OBJECT_FAILED ? "CREATE_OBJECT_FAILED" : "EXCEPTION_" + number(exception);
  for (auto *list : {&m->creating, &m->airports, &m->lists}) {
    const auto w = find(*list, [&](const Waiting &x) { return x.packet == packet; });
    if (w == list->end()) continue;
    if (!w->unwanted) fail(w->ask, why);
    list->erase(w);
    return;
  }
  fail(0, why); // nobody asked for it: the panel only writes it down
}

void second() {
  for (auto *list : {&m->creating, &m->airports, &m->lists}) for (Waiting &w : *list) {
    if (++w.seconds <= 10 || w.unwanted) continue;
    fail(w.ask, "NO_REPLY");
    w.unwanted = true;
  }
  for (auto *list : {&m->creating, &m->airports, &m->lists}) list->erase(std::remove_if(list->begin(), list->end(), [](const Waiting &w) { return w.seconds > 120; }), list->end());
}

void happened(const SIMCONNECT_RECV_EVENT &e) {
  switch (e.uEventID) {
    case SECOND: second(); [[fallthrough]]; // it also sends, in case frames stop coming
    case FRAME:
    case PAUSED_FRAME: send(); break;
    case FLIGHT_LOADED: m->loading = true; newFlight(); break;
    // What was placed while the scenery loaded may be gone too. Later starts are only the end of a menu.
    case SIM_START: if (m->loading) newFlight(); m->loading = false; break;
    case OBJECT_REMOVED: {
      const auto own = std::find(m->objects.begin(), m->objects.end(), e.dwData);
      if (own == m->objects.end()) break; // somebody else's, or removed from here
      m->objects.erase(own);
      m->gone.push_back(e.dwData);
      break;
    }
  }
}

void moved(const SIMCONNECT_RECV_SIMOBJECT_DATA &data) {
  if (data.dwRequestID != AIRCRAFT || data.dwSize < offsetof(SIMCONNECT_RECV_SIMOBJECT_DATA, dwData) + 24) return;
  double at[3];
  std::memcpy(at, &data.dwData, sizeof at);
  m->known = std::isfinite(at[0]) && std::isfinite(at[1]);
  if (m->known) { m->lat = at[0]; m->lon = at[1]; m->zulu = at[2]; }
}

void hearSimulator(SIMCONNECT_RECV *data, DWORD, void *) {
  if (!m) return;
  switch (data->dwID) {
    case SIMCONNECT_RECV_ID_EVENT:
    case SIMCONNECT_RECV_ID_EVENT_OBJECT_ADDREMOVE:
    case SIMCONNECT_RECV_ID_EVENT_FILENAME:
    case SIMCONNECT_RECV_ID_EVENT_FRAME: happened(*static_cast<SIMCONNECT_RECV_EVENT *>(data)); break;
    case SIMCONNECT_RECV_ID_EXCEPTION: { const auto *e = static_cast<SIMCONNECT_RECV_EXCEPTION *>(data); refused(e->dwSendID, e->dwException); break; }
    case SIMCONNECT_RECV_ID_ASSIGNED_OBJECT_ID: { const auto *o = static_cast<SIMCONNECT_RECV_ASSIGNED_OBJECT_ID *>(data); created(o->dwRequestID, o->dwObjectID); break; }
    case SIMCONNECT_RECV_ID_SIMOBJECT_DATA: moved(*static_cast<SIMCONNECT_RECV_SIMOBJECT_DATA *>(data)); break;
    case SIMCONNECT_RECV_ID_AIRPORT_LIST: keepNear(*static_cast<SIMCONNECT_RECV_FACILITIES_LIST *>(data)); break;
    case SIMCONNECT_RECV_ID_FACILITY_DATA: keepRow(*static_cast<SIMCONNECT_RECV_FACILITY_DATA *>(data)); break;
    case SIMCONNECT_RECV_ID_FACILITY_DATA_END: endAirport(static_cast<SIMCONNECT_RECV_FACILITY_DATA_END *>(data)->RequestId); break;
  }
}
} // namespace

extern "C" MSFS_CALLBACK void module_init() {
  m = new Module;
  fsCommBusRegister(ASK, hearPanel, nullptr);
  m->open = SUCCEEDED(SimConnect_Open(&m->sim, "Open-NOTAM", nullptr, 0, 0, 0));
  if (!m->open) return send();
  // The children go inside the airport, after its own fields.
  const auto define = [](const Text &field) { SimConnect_AddToFacilityDefinition(m->sim, DEFINITION, field.c_str()); };
  for (const Block &b : BLOCKS) {
    define(Text("OPEN ") + b.name);
    for (const Field &f : b.fields) if (f.name) define(f.name);
    if (&b != BLOCKS) define(Text("CLOSE ") + b.name);
  }
  define("CLOSE AIRPORT");
  constexpr struct { Event event; const char *name; } EVENTS[] = {
    {FRAME, "Frame"}, {PAUSED_FRAME, "PauseFrame"}, {SECOND, "1sec"}, {FLIGHT_LOADED, "FlightLoaded"}, {SIM_START, "SimStart"}, {OBJECT_REMOVED, "ObjectRemoved"},
  };
  for (const auto &e : EVENTS) SimConnect_SubscribeToSystemEvent(m->sim, e.event, e.name);
  for (const char *name : {"PLANE LATITUDE", "PLANE LONGITUDE"}) SimConnect_AddToDataDefinition(m->sim, AIRCRAFT, name, "degrees");
  SimConnect_AddToDataDefinition(m->sim, AIRCRAFT, "ZULU TIME", "seconds");
  SimConnect_RequestDataOnSimObject(m->sim, AIRCRAFT, AIRCRAFT, SIMCONNECT_OBJECT_ID_USER, SIMCONNECT_PERIOD_SECOND);
  // Once is enough in here: from now on the simulator calls it by itself.
  SimConnect_CallDispatch(m->sim, hearSimulator, nullptr);
}

extern "C" MSFS_CALLBACK void module_deinit() {
  if (!m) return;
  fsCommBusUnregisterAll();
  if (m->open) {
    clear();
    SimConnect_Close(m->sim);
  }
  delete m;
  m = nullptr;
}
