# baml memory leak repro

run the fake openai server first:

```
python3 fake_openai_server.py
```

then run the go program:

```
go run main.go
```

the fake server has a `-c` flag that sets the chunk size (characters per SSE
chunk). smaller values = more chunks = worse memory leak. try `-c 8` or `-c 4`
to make it more obvious.

## the issue

RSS memory never drops no matter how aggressively we try to release it back to
the OS (even with `debug.FreeOSMemory()` and repeated GC cycles).

## investigation

i've included `baml_logs.patch` with some debug logging i applied to canary to
get insight into what's happening with memory management in the cffi layer. what
i observe is that the strong count of certain `Arc` pointers shoots up into the
thousands during streaming, which is alarming.
