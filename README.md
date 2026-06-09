# INS-toolkit

主要用于处理 INS 数据时常会遇到的一些工具，例如格式统一、施加旋转等

## ins-convert

用于统一解算结果文件

rtklib, gici, IE, SensNav GT, NMEA GPEBL 等软件的输出格式不同，本工具将其统一为一种格式

定义的标准格式能够被 rtkplot 识别位置部分

使用方法：

```sh
pip install -e .
ins-convert -h
```

## export_to_kfgins_gnss

将标准格式导出为 [KF-GINS](https://github.com/i2Nav-WHU/KF-GINS) 所接受的 GNSS 输入格式

该格式不带 Header

## imu_to_antenna

用于将 IMU 坐标转换为天线相位中心 (APC) 的坐标

有些软件输出的是 IMU 坐标，有些则是 APC，一定要分清楚

## ins-imu-gap-detector

用于分析数据文件的时间戳间隔。

该工具仅读取文件的**第一列**作为时间戳（支持 Unix 时间戳或周内秒等任何数值格式），并分析其间隔。

使用方法：
```sh
# 仅分析第一列的时间间隔
ins-imu-gap-detector input.txt

# 分析间隔并根据理想频率计算丢帧/间隙数
ins-imu-gap-detector input.txt --freq 200
```
该工具会输出两个文件：
1. `input_dt.txt`: 按原始顺序包含时间戳及时间间隔（可选 GapCount）。
2. `input_dt_sorted.txt`: 按时间间隔绝对值降序排列的结果，便于发现时间戳跳变、丢失或大幅度延迟。

## IMU 格式说明

行业内有统一的标准 .imr 格式，但是是非文本格式

同时还有二进制文件

[GICI](https://github.com/chichengcn/gici-open) 提供了转换工具：

- imupack_to_text: Timestamp (GICI 所接受的imutext格式，unix)
- imr_to_text: Tow

两个转出来的结果时间戳部分是不一样的

而 KF-GINS 接受的输入又不一样，而且它需要的是增量输入，而且是角度在前速度在后
