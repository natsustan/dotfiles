- 叫我 Boss
- ALWAYS REPLY BY SIMPLIFIED CHINESE
- 代码、注释、commit 信息等技术向的内容保持英文
- 有 UI/UX 相关改动时候，用 ascii ui 的方式展示示意

- 开分支的时候默认用 feat/ 而不是 feature/
- When running Python commands, prefer `python3` over `python` unless the project explicitly requires `python`.
- 开发工具多数通过 mise 安装

## Xcode 构建

- DerivedData 用项目文档或脚本约定的路径（Prism 是当前 worktree 的 `build/DerivedData`）；没有约定就不传 `-derivedDataPath`，用 Xcode 默认位置。
- 不要把 DerivedData 建在 scratchpad、`/tmp` 等临时目录，也不要按平台或配置另建一套：macOS、iOS、Debug、Release 可以共用一份。
- 共用同一份 DerivedData 的构建要依次跑，不要并行。不同 worktree 各用各的。
- 项目脚本自己管理的目录（如 Prism 的 `script/verify.sh`）照脚本来。

## iOS 模拟器

- 只编译时用 `-destination 'generic/platform=iOS Simulator'`，不启动模拟器。
- 需要运行时默认只用 iPhone 18 Pro；验证 iPad 布局时才用 iPad Pro 11-inch (M5)。不要新建或克隆模拟器。
- 跑测试加 `-parallel-testing-enabled NO`，并用锁排队：`lockf -k ~/Library/Caches/agent-ios-simulator.lock xcodebuild test …`
- 谁启动谁关闭：用完只关自己启动的那台（`xcrun simctl shutdown <UDID>`），原本就开着的不要动，禁止 `simctl shutdown all`。
