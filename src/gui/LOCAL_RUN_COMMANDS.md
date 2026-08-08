# Eco Game Runtime 本地命令

本文件是 `src/gui/README.md` 所描述 GUI runtime 的唯一可执行命令入口；README 只说明架构和使用边界，不重复命令。

## 查看已有共享帧流

```bash
./build/eco_game_runtime --stream ../eco_live.bin
```

可附加 `--project-root <路径>`、`--config-dir <路径>` 或 `--python <可执行文件>` 覆盖默认项目、配置和 Python 解释器位置。

## Python 依赖

```bash
python -m pip install numpy
```

## C++ 构建

```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release
```

## 运行

```bash
./build/eco_game_runtime ../eco_live.bin
```

Windows：

```powershell
.\build\Release\eco_game_runtime.exe ..\eco_live.bin
```
