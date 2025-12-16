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

## export_to_kfgins_gnss

将标准格式导出为 [KF-GINS](https://github.com/i2Nav-WHU/KF-GINS) 所接受的 GNSS 输入格式

该格式不带 Header

## imu_to_antenna

用于将 IMU 坐标转换为天线相位中心 (APC) 的坐标

有些软件输出的是 IMU 坐标，有些则是 APC，一定要分清楚