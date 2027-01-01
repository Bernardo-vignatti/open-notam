// Only for the build without the SDK. The C++ library expects exceptions, and the module has none: where it would throw, it stops.
#include <cstdlib>
#include <new>
#include <string>

void *operator new(std::size_t size) {
  if (void *p = std::malloc(size ? size : 1)) return p;
  __builtin_trap();
}
void operator delete(void *p) noexcept { std::free(p); }
void operator delete(void *p, std::size_t) noexcept { std::free(p); }

_LIBCPP_BEGIN_NAMESPACE_STD
#if _LIBCPP_VERSION >= 200000
void __libcpp_verbose_abort(const char *, ...) noexcept { __builtin_trap(); }
#else
void __libcpp_verbose_abort(const char *, ...) { __builtin_trap(); }
#endif
_LIBCPP_END_NAMESPACE_STD
