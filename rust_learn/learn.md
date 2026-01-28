# Rust 开发环境常用命令速查表

## 1. 安装与版本管理 (rustup)

```bash
# 安装 Rust (macOS/Linux)
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# 查看当前 Rust 版本
rustc --version

# 查看 Cargo 版本
cargo --version

# 更新 Rust 到最新稳定版
rustup update

# 切换到 nightly 版本
rustup default nightly

# 切换回 stable 版本
rustup default stable

# 查看已安装的工具链
rustup show

# 添加组件 (如 rust-analyzer)
rustup component add rust-analyzer
rustup component add clippy
rustup component add rustfmt
```

---

## 2. 项目管理 (cargo)

### 创建项目

```bash
# 创建新的二进制项目
cargo new my_project

# 创建新的库项目
cargo new my_lib --lib

# 在当前目录初始化项目
cargo init
```

### 构建与运行

```bash
# 构建项目 (debug 模式)
cargo build

# 构建项目 (release 模式，优化后)
cargo build --release

# 运行项目
cargo run

# 运行 release 版本
cargo run --release

# 仅检查代码是否能编译 (比 build 更快)
cargo check
```

### 测试

```bash
# 运行所有测试
cargo test

# 运行指定名称的测试
cargo test test_name

# 显示测试中的 println! 输出
cargo test -- --nocapture

# 运行被忽略的测试
cargo test -- --ignored
```

### 文档

```bash
# 生成文档
cargo doc

# 生成文档并在浏览器打开
cargo doc --open
```

---

## 3. 依赖管理

```bash
# 添加依赖 (需要 cargo-edit，或手动编辑 Cargo.toml)
cargo add serde
cargo add tokio --features full

# 移除依赖
cargo remove serde

# 更新依赖到最新兼容版本
cargo update

# 查看依赖树
cargo tree
```

> 💡 **提示**: 如果 `cargo add` 不可用，先安装: `cargo install cargo-edit`

---

## 4. 代码质量工具

```bash
# 代码格式化
cargo fmt

# 检查格式是否正确 (CI 用)
cargo fmt -- --check

# 代码静态分析 (Clippy)
cargo clippy

# 修复 Clippy 建议
cargo clippy --fix

# 修复编译器建议的问题
cargo fix
```

---

## 5. 调试与分析

```bash
# 查看编译时展开的宏
cargo expand

# 查看汇编输出
cargo asm

# 运行基准测试 (需要 nightly)
cargo bench

# 清理构建产物
cargo clean
```

---

## 6. 发布与打包

```bash
# 打包 crate
cargo package

# 发布到 crates.io
cargo publish

# 本地安装二进制
cargo install --path .

# 从 crates.io 安装工具
cargo install ripgrep
```

---

## 7. 常用快捷流程

| 场景 | 命令 |
|------|------|
| 快速检查语法错误 | `cargo check` |
| 开发时运行 | `cargo run` |
| 发布前构建 | `cargo build --release` |
| 提交前检查 | `cargo fmt && cargo clippy && cargo test` |

---

## 8. 环境变量

```bash
# 显示详细编译过程
RUST_BACKTRACE=1 cargo run

# 显示完整回溯信息
RUST_BACKTRACE=full cargo run

# 设置日志级别 (配合 env_logger)
RUST_LOG=debug cargo run
```

---

## 9. 常用第三方工具

```bash
# 安装 cargo-watch (文件变化时自动运行)
cargo install cargo-watch

# 使用 cargo-watch
cargo watch -x run
cargo watch -x test

# 安装 cargo-edit (添加/删除依赖)
cargo install cargo-edit

# 安装 cargo-expand (查看宏展开)
cargo install cargo-expand
```

---

## 10. 快速参考卡片

```
┌─────────────────────────────────────────────────────────┐
│                    Rust 命令速查                         │
├─────────────────────────────────────────────────────────┤
│  rustup update          更新 Rust                       │
│  cargo new <name>       创建项目                        │
│  cargo build            编译项目                        │
│  cargo run              运行项目                        │
│  cargo test             运行测试                        │
│  cargo check            快速语法检查                    │
│  cargo fmt              格式化代码                      │
│  cargo clippy           代码检查                        │
│  cargo doc --open       查看文档                        │
└─────────────────────────────────────────────────────────┘
```

---

> 📚 **学习资源**:
> - [The Rust Book](https://doc.rust-lang.org/book/) - 官方入门教程
> - [Rust by Example](https://doc.rust-lang.org/rust-by-example/) - 示例学习
> - [Rustlings](https://github.com/rust-lang/rustlings) - 练习题
