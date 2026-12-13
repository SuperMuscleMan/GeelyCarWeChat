# GeelyCarWeChat

吉利银河 L6 G733 车载微信适配研究（非官方）。RC2 得到实车功能正常的反馈，RC3 最短长按 1350 ms，尚待实车回归；仅限停车 P 挡零车速验证。

| 按键 | 短按 | 长按 |
|---|---|---|
| 星号 119 | 原车 360 全景 | 微信确认 (1,2) |
| 右侧左下角 200082 | 保留原功能 | 微信取消 (1,3) |
| 语音键 200231 | DuerOS | HiCar |

## 文档与源码

- [详细折腾记录](docs/research.md) · [个人博客](https://supermuscleman.github.io/#/note/geely-l6-wechat)
- [输入文件指纹](docs/inputs-sha256.tsv)
- [实车关键证据](evidence/verified-excerpts.md)
- [版本记录](CHANGELOG.md)
- [安全限制](SECURITY.md)
- [Java 双键预研核心](src/adapter-dual-calibrated/README.md)

Java 预研核心不是实际 APK 内的新增 DEX。完整历史归档及输入 APK 在个人离线档案中；本仓库以实际上传的文件为准，不代表全部历史材料已经公开。未核实第三方 APK 分发授权，不分发厂商二进制、私钥或未脱敏原始日志。自研代码尚未选定许可证。
