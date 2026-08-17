# INS-toolkit

主要用于处理 INS 数据时常会遇到的一些工具，例如格式统一、施加旋转等

## ins-convert

用于统一解算结果文件

rtklib, gici, IE 等软件的输出格式不同，本工具将其统一为一种格式

定义的标准格式能够被 rtkplot 识别位置部分

使用方法：

```sh
pip install -e .
ins-convert -h
```

## ins-coord

坐标转换工具，基于 [pymap3d](https://github.com/geospace-code/pymap3d) 实现 ECEF、WGS84（BLH）、ENU 坐标系之间的转换

使用方法：

```sh
pip install -e .

# ECEF XYZ -> WGS84 BLH
ins-coord xyz2blh -2148744.0 4426641.0 4044655.0

# WGS84 BLH -> ECEF XYZ
ins-coord blh2xyz 39.6085965 115.8924858 86.6467
```