# V3 RC3 — 最新候选版（停车测试）

日期：2026-12-13。RC2 已得到车主实车功能正常的反馈，RC3 尚未实车验收，不是稳定版或道路安全认证。

## 功能及变更

- 星号键（119）长按：微信原生确认/唤醒 (1,2)。
- 右侧左下角键（200082）长按：微信原生取消 (1,3)。
- 两键阈值 1500 ms → 1350 ms，最大 8000 ms，松开触发，去重 350 ms。
- 保留原车短按、DuerOS、HiCar、登录、车辆状态和音频检查。
- 仅支持 P 挡与零车速条件下测试，尚未开放行车模式。

## 安装包及指纹

| 项目 | 值 |
|---|---|
| 文件名 | wechat_car_L6_V3_RC3.apk |
| 大小 | 45,389,477 bytes |
| SHA-256 | `49b1e5c840653c99edc272e8c3e7e1b7c9ab7202699b7868090f11a42511c8da` |
| 签名证书 SHA-256 | `398ca39acc8ea05dd9e6a68cceffcb44f407b73059d299b26207f5614283a90c` |

**本候选版仅发布自研源码、补丁、Review 和校验清单，不提供公开 APK 下载。** 未确认第三方微信、原车系统 APK 及派生 APK 的公开分发权。安装包指纹用于核对已有合法副本，不代表官方签名或认证。

[GitHub 预发布与附件](https://github.com/SuperMuscleMan/GeelyCarWeChat/releases/tag/v3.0.0-rc3)

## 原始构建器

[历史打包脚本与说明](../src/rc3/README.md) · [构建文档](../docs/build.md) · [原版 APK 复核](../tests/rc3-artifact-verification.txt)

构建需精确匹配的 RC2 输入，本仓库不提供该输入。不改原签名 APK；自行签名的产物通常不能覆盖以旧证书签名的版本。

## 增量构建

使用 [RC2 → RC3 精确补丁](../src/rc3/patch_rc2_to_rc3.py)。需要已有合法取得的、指纹完全一致的 RC2；不适用于原始 1.0.9 或其他版本。

```sh
python3 src/rc3/patch_rc2_to_rc3.py wechat_car_L6_V3_RC2.apk RC3-unsigned.apk
```

输出与原 RC3 的全部 2598 个非签名 ZIP 条目逐字节相同。使用自己的官方 Android SDK 工具 zipalign、apksigner 对输出对齐签名并验证；原签名私钥不公开，不同证书通常无法覆盖现有安装。不要把 unsigned 文件当作可安装包。

## Review

- 历史完整生成器重新构建，70 项实际 DEX 模拟路径测试通过。
- 精确增量补丁独立重建，再次通过 70 项模拟测试。
- RC2 → RC3 非签名条目仅 classes3.dex 变化；实际字节变化为版本日志、阈值及 DEX 校验头。
- 本次复核原 RC3 ZIP CRC 通过；apksigner 在 Android 11（API 30）验证 APK Signature Scheme v2 通过，RC2 与 RC3 证书一致。不把 API 30 下未采用的 v1 记作验证通过。自签证书不代表官方认证。
- 未执行 RC3 ART 实车验收；不宣称行车可用。

[模拟测试记录](../tests/rc3-recheck.txt) · [安全限制](../SECURITY.md) · [研究文章](https://supermuscleman.github.io/#/note/geely-l6-wechat)

停车验收：长按星号约 1.5 秒松开、取消、重复唤醒、播放音乐时测试、确认原车短按仍正常。出现原车冲突时停止测试，回退已验证的 RC2；回退安装取决于版本及签名兼容性。
