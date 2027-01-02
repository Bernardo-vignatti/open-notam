// The little of MSFS that the module uses, written from the public documentation of the 2020 SDK, so that it can be built without the SDK.
// https://docs.flightsimulator.com/html/Programming_Tools/SimConnect/SimConnect_SDK.htm
// https://docs.flightsimulator.com/html/Programming_Tools/WASM/Communication_API/Communication_API.htm
#pragma once
#include <cstdint>

using DWORD = std::uint32_t;
using HRESULT = std::int32_t;
using HWND = void *;
using HANDLE = std::uint64_t; // inside the simulator a handle has 64 bits
#define SUCCEEDED(result) ((result) >= 0)
#define MSFS_CALLBACK __attribute__((visibility("default"), used))
/** The simulator gives these by name. Anything else that is missing stops the build. */
#define GIVEN(name) __attribute__((import_module("env"), import_name(#name))) name

struct SIMCONNECT_RECV { DWORD dwSize, dwVersion, dwID; };
struct SIMCONNECT_RECV_EXCEPTION : SIMCONNECT_RECV { DWORD dwException, dwSendID, dwIndex; };
struct SIMCONNECT_RECV_EVENT : SIMCONNECT_RECV { DWORD uGroupID, uEventID, dwData; };
struct SIMCONNECT_RECV_ASSIGNED_OBJECT_ID : SIMCONNECT_RECV { DWORD dwRequestID, dwObjectID; };
struct SIMCONNECT_RECV_SIMOBJECT_DATA : SIMCONNECT_RECV { DWORD dwRequestID, dwObjectID, dwDefineID, dwFlags, dwentrynumber, dwoutof, dwDefineCount, dwData; };
struct SIMCONNECT_RECV_FACILITY_DATA : SIMCONNECT_RECV { DWORD UserRequestId, UniqueRequestId, ParentUniqueRequestId, Type; bool IsListItem; DWORD ItemIndex, ListSize, Data; };
struct SIMCONNECT_RECV_FACILITY_DATA_END : SIMCONNECT_RECV { DWORD RequestId; };
struct SIMCONNECT_RECV_FACILITIES_LIST : SIMCONNECT_RECV { DWORD dwRequestID, dwArraySize, dwEntryNumber, dwOutOf; };
struct SIMCONNECT_DATA_INITPOSITION { double Latitude, Longitude, Altitude, Pitch, Bank, Heading; DWORD OnGround, Airspeed; };

enum : DWORD {
  SIMCONNECT_RECV_ID_EXCEPTION = 1, SIMCONNECT_RECV_ID_EVENT = 4, SIMCONNECT_RECV_ID_EVENT_OBJECT_ADDREMOVE = 5, SIMCONNECT_RECV_ID_EVENT_FILENAME = 6, SIMCONNECT_RECV_ID_EVENT_FRAME = 7, SIMCONNECT_RECV_ID_SIMOBJECT_DATA = 8,
  SIMCONNECT_RECV_ID_ASSIGNED_OBJECT_ID = 12, SIMCONNECT_RECV_ID_AIRPORT_LIST = 18, SIMCONNECT_RECV_ID_FACILITY_DATA = 28, SIMCONNECT_RECV_ID_FACILITY_DATA_END = 29,
};
enum : DWORD {
  SIMCONNECT_FACILITY_DATA_AIRPORT = 0, SIMCONNECT_FACILITY_DATA_RUNWAY = 1, SIMCONNECT_FACILITY_DATA_TAXI_POINT = 14, SIMCONNECT_FACILITY_DATA_TAXI_PARKING = 15,
  SIMCONNECT_FACILITY_DATA_TAXI_PATH = 16, SIMCONNECT_FACILITY_DATA_TAXI_NAME = 17,
};
enum : DWORD { SIMCONNECT_EXCEPTION_CREATE_OBJECT_FAILED = 22 };
enum : DWORD { SIMCONNECT_OBJECT_ID_USER = 0 };
enum SIMCONNECT_FACILITY_LIST_TYPE : int { SIMCONNECT_FACILITY_LIST_TYPE_AIRPORT = 0 };
enum SIMCONNECT_PERIOD : int { SIMCONNECT_PERIOD_SECOND = 4 };
enum SIMCONNECT_DATATYPE : int { SIMCONNECT_DATATYPE_FLOAT64 = 4 };
enum FsCommBusBroadcastFlags : unsigned char { FsCommBusBroadcast_JS = 1 };

extern "C" {
HRESULT GIVEN(SimConnect_Open)(HANDLE *, const char *name, HWND, DWORD, HANDLE, DWORD);
HRESULT GIVEN(SimConnect_Close)(HANDLE);
HRESULT GIVEN(SimConnect_CallDispatch)(HANDLE, void (*)(SIMCONNECT_RECV *, DWORD, void *), void *);
HRESULT GIVEN(SimConnect_GetLastSentPacketID)(HANDLE, DWORD *);
HRESULT GIVEN(SimConnect_SubscribeToSystemEvent)(HANDLE, DWORD event, const char *name);
HRESULT GIVEN(SimConnect_AddToDataDefinition)(HANDLE, DWORD definition, const char *name, const char *unit, SIMCONNECT_DATATYPE = SIMCONNECT_DATATYPE_FLOAT64, float epsilon = 0, DWORD datum = 0xffffffff);
HRESULT GIVEN(SimConnect_RequestDataOnSimObject)(HANDLE, DWORD request, DWORD definition, DWORD object, SIMCONNECT_PERIOD, DWORD flags = 0, DWORD origin = 0, DWORD interval = 0, DWORD limit = 0);
HRESULT GIVEN(SimConnect_AddToFacilityDefinition)(HANDLE, DWORD definition, const char *field);
HRESULT GIVEN(SimConnect_RequestFacilityData)(HANDLE, DWORD definition, DWORD request, const char *icao, const char *region = "");
HRESULT GIVEN(SimConnect_RequestFacilitiesList_EX1)(HANDLE, SIMCONNECT_FACILITY_LIST_TYPE, DWORD request);
HRESULT GIVEN(SimConnect_AICreateSimulatedObject)(HANDLE, const char *title, SIMCONNECT_DATA_INITPOSITION, DWORD request);
HRESULT GIVEN(SimConnect_AIRemoveObject)(HANDLE, DWORD object, DWORD request);
bool GIVEN(fsCommBusRegister)(const char *event, void (*)(const char *, unsigned int, void *), void * = nullptr);
bool GIVEN(fsCommBusUnregisterAll)();
bool GIVEN(fsCommBusCall)(const char *event, const char *text, unsigned int size, FsCommBusBroadcastFlags);
}
