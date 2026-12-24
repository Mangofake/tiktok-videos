// Windows only: put stdout in binary mode so raw RGB frames are not altered by CRLF translation.
#if defined(_WIN32)
#include <io.h>
#include <fcntl.h>
#include <cstdio>
static const int binstdout_init_ = (_setmode(_fileno(stdout), _O_BINARY), 0);
#endif
