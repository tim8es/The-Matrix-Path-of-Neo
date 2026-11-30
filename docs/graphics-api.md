# M1: Static graphics API evidence

Run against each original executable independently:

`python tools/pe_imports.py "D:\Games\Path of Neo\Matrix3.exe"`

The tool reads the regular import directory of PE32 and PE32+ files without execution. Graphics candidates are based on DLL names, not proof of a live renderer. Dynamic LoadLibrary calls, delayed imports, proxy DLLs and imports of dependencies are not resolved. DXGI alone is not treated as an API version. A missing candidate does not establish absence of a graphics backend.

Next, confirm the loaded modules and graphics device creation on a staged Windows installation using a compatible runtime capture or debugger. Record hash, version, settings, API and evidence. No patching until this gate is met. Tests use synthetic PE structures only.
