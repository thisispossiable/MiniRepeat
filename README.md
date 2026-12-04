# MiniRepeat

## English quick start

MiniRepeat is an IMP-style integer language with fixed-count iteration.
`repeat a times { ... }` evaluates `a` once before the loop starts.
It is a tree-walking interpreter, not a compiler.

Requires Python 3.10 or later; there are no third-party dependencies.
After cloning or downloading this repository, open a terminal in its root directory:

```powershell
python minirepeat.py examples\addition.mr 2 3
python minirepeat.py examples\half.mr 5
python minirepeat.py examples\factorial.mr 5
python minirepeat.py examples\fibonacci.mr 6
python minirepeat.py examples\repeat_snapshot.mr 3
python minirepeat.py examples\while_recheck.mr 3
python -m unittest -v
```

The six program outputs are `5`, `2`, `120`, `8`, `3`, and `1`.
On macOS/Linux, use `python3` if necessary and replace backslashes in example paths
with forward slashes.

Pass one or more non-negative integers after the source-file path. They initialise
`input0`, `input1`, etc.; the interpreter prints the final value of `result`.
Addition needs two inputs. Variables must be assigned before reading. Internally,
values and results may be negative integers. Arithmetic uses Python integers:
there is no fixed-width overflow, but memory, running time and Python's decimal
conversion limits apply.

Assignments use `:=` and end in `;`. Blocks use braces and have no local scope.
Arithmetic supports `+`, `-`, `*`, unary minus and parentheses. Conditions use
`==`, `!=`, `<`, `<=`, `>` or `>=`; `if` requires `else`. A `#` begins a comment.
Negative repeat counts, undefined variables, syntax errors, a missing `result`
and file-reading failures are reported as errors with a nonzero exit status.

In the snapshot example, the body sets `count` to zero, but `repeat` still runs
three times. The comparison program uses `while count > 0` with the same body
and runs once. A finite repeat count guarantees completion only if each execution
of its body terminates. There is no execution-step limit or performance benchmark.

AI assisted with the design discussion and generation of the initial interpreter,
examples, tests and documentation.

## 中文学习与演示说明

一个基于课程 IMP 的小语言。它保留整数变量、赋值、条件判断和 `while`，增加固定次数的
`repeat`：进入循环时只计算一次次数，即使循环体改变了相关变量，次数也不会改变。

本项目由 AI 辅助编写。提交前请运行、阅读、修改并确保自己理解代码和语义；报告中应如实
说明实际的 AI 使用和与其他学生的协作情况。

## 1. 运行和复现

需要 Python 3.10 或更新版本，无需安装第三方库。在 Windows PowerShell 中执行：

```powershell
cd "C:\Users\76560\Desktop\plpd\minirepeat"
python --version
python .\minirepeat.py .\examples\addition.mr 2 3
python .\minirepeat.py .\examples\half.mr 5
python .\minirepeat.py .\examples\factorial.mr 5
python .\minirepeat.py .\examples\fibonacci.mr 6
python .\minirepeat.py .\examples\repeat_snapshot.mr 3
python -m unittest -v
```

五次运行依次输出 `5`、`2`、`120`、`8`、`3`；测试末尾应显示 `OK`。其他机器请将
`cd` 后的路径改成项目所在目录。命令格式：

```text
python minirepeat.py 程序文件 第一个输入 [第二个输入 ...]
```

输入至少一个非负整数，依次绑定为 `input0`、`input1`……；执行结束后输出变量 `result`。
例如加法程序需要两个输入。输入变量可以像普通变量一样被重新赋值。程序必须给 `result`
赋值。语言内部和输出可以是负整数；本作业的五个示例在自然数输入下返回自然数。

变量必须先赋值才能读取，未提供的输入变量也一样；这与课程 `imp.hs` 中未指定位置默认为
0 的约定不同。未定义变量、负数的 `repeat` 次数、无 `result`、语法错误和文件读取错误
都会显示错误并以非零状态退出。

Python 整数计算不会像固定宽度整数那样溢出，但受内存、执行时间和 Python 对超长十进制
整数的转换限制。`while` 程序可能不终止；本解释器没有设置执行步数上限。

## 2. 具体语法

```text
# 以 # 开头的行内内容是注释
x := input0 + 1;
if x > 2 {
    result := x;
} else {
    result := 0;
}

while x > 0 {
    x := x - 1;
}

repeat input0 + 1 times {
    result := result + 1;
}
```

赋值以分号结束。`if` 必须有 `else`，比较运算符为 `== != < <= > >=`，只用于
`if` 和 `while` 的条件。算术支持 `+ - *`、一元负号和括号，乘法优先于加减。
标识符由英文字母或下划线开头，后面可有字母、数字和下划线；`if`、`else`、
`while`、`repeat`、`times` 是保留字。代码块不创建局部作用域。

## 3. 展示步骤：约 5 分钟

1. 打开 `examples\addition.mr`，解释 `input0`、`input1` 是命令行输入，`result` 是输出。
   运行 `python .\minirepeat.py .\examples\addition.mr 2 3`，得到 `5`。
2. 打开 `examples\factorial.mr`。从 `result = 1` 和 `factor = 1` 开始，每次乘上当前
   `factor`，再加一。运行 `python .\minirepeat.py .\examples\factorial.mr 5`，得到 `120`。
   输入 `0` 时执行零次，得到 `1`。
3. 打开 `examples\repeat_snapshot.mr`，运行
   `python .\minirepeat.py .\examples\repeat_snapshot.mr 3`，结果为 `3`。虽然循环体不断
   把 `count` 设为零，次数只在进入时读取一次。运行
   `python .\minirepeat.py .\examples\while_recheck.mr 3` 则输出 `1`，
   因为 `while` 会重新检查条件。
4. 打开 `minirepeat.py`，解释：`tokenize` 拆分词法单元，`Parser` 把文本变成 AST，
   `evaluate` 计算表达式，`execute` 按语句类型执行；`state` 字典保存变量值。
5. 运行 `python -m unittest -v`，说明测试包含零输入、奇偶数、两个 `if` 分支、嵌套
   循环、未定义变量和非法次数。

## 4. 报告可用的形式化素材

以下是设计说明，不是可以未经理解直接提交的最终报告。用自己的话说明并核对每一条规则。

### 抽象语法

令 `n` 为整数、`x` 为变量名、`op ∈ {+, −, ×}`、`cmp ∈ {=, ≠, <, ≤, >, ≥}`：

```text
a ::= n | x | a op a
b ::= a cmp a
c ::= x := a | if b then C else C | while b do C | repeat a times C
C ::= ε | c ; C
```

`ε` 是空语句序列。具体语法中的一元负号 `-a` 解析为 `0 - a`。块是语句序列，不引入
局部作用域。注意抽象语法不要求与源程序的标点完全相同。

### 大步操作语义

状态 `σ` 是变量到整数的**有限部分映射**。`σ[x ↦ v]` 表示更新变量 `x`。
算术表达式记为 `⟨a, σ⟩ ⇓ v`，条件记为 `⟨b, σ⟩ ⇓ true/false`，语句序列记为
`⟨C, σ⟩ ⇓ σ′`。算术、比较及赋值规则如下（`op` 和 `cmp` 按对应的整数运算解释）：

```text
                           x ∈ dom(σ)
───────────────           ─────────────────
⟨n, σ⟩ ⇓ n               ⟨x, σ⟩ ⇓ σ(x)

⟨a1, σ⟩ ⇓ v1     ⟨a2, σ⟩ ⇓ v2
────────────────────────────────────
⟨a1 op a2, σ⟩ ⇓ v1 op v2

⟨a1, σ⟩ ⇓ v1     ⟨a2, σ⟩ ⇓ v2
────────────────────────────────────
⟨a1 cmp a2, σ⟩ ⇓ (v1 cmp v2)

⟨a, σ⟩ ⇓ v
──────────────────────────────
⟨x := a, σ⟩ ⇓ σ[x ↦ v]
```

执行空序列不改变状态。顺序、分支和 `while` 的规则：

```text
⟨ε, σ⟩ ⇓ σ

⟨c, σ⟩ ⇓ σ1     ⟨C, σ1⟩ ⇓ σ2
────────────────────────────────
⟨c ; C, σ⟩ ⇓ σ2

⟨b, σ⟩ ⇓ true     ⟨C1, σ⟩ ⇓ σ′
───────────────────────────────────
⟨if b then C1 else C2, σ⟩ ⇓ σ′

⟨b, σ⟩ ⇓ false    ⟨C2, σ⟩ ⇓ σ′
───────────────────────────────────
⟨if b then C1 else C2, σ⟩ ⇓ σ′

⟨b, σ⟩ ⇓ false
─────────────────────────────
⟨while b do C, σ⟩ ⇓ σ

⟨b, σ⟩ ⇓ true    ⟨C, σ⟩ ⇓ σ1    ⟨while b do C, σ1⟩ ⇓ σ2
───────────────────────────────────────────────────────────
⟨while b do C, σ⟩ ⇓ σ2
```

定义辅助关系 `Repeat(k, C, σ) ⇓ σ′` 表示从状态 `σ` 开始执行 `C` 恰好 `k` 次，
其中 `k` 是自然数：

```text
────────────────────────
Repeat(0, C, σ) ⇓ σ

⟨C, σ⟩ ⇓ σ1     Repeat(k, C, σ1) ⇓ σ2
────────────────────────────────────────
Repeat(k+1, C, σ) ⇓ σ2

⟨a, σ⟩ ⇓ k     k ≥ 0     Repeat(k, C, σ) ⇓ σ′
─────────────────────────────────────────────────
⟨repeat a times C, σ⟩ ⇓ σ′
```

最后一条规则只在初始状态中计算一次 `a`；辅助关系之后使用固定的 `k`。非法程序、
读取未定义变量和负次数没有上述正常求值规则；实现会报错。无限循环也没有最终的大步
求值结果。规则没有证明实现正确；测试只能提供证据，不能替代形式证明。

## 5. 常见答辩问题

- **AST 是什么？** 程序的树状结构。例如 `2 + 3 * 4` 是加法节点，其右边是乘法节点。
- **解析器为什么需要优先级？** 保证上例算出 14，而不是 20。`expression` 处理加减，
  `term` 处理乘法。
- **状态是什么？** 当前变量及其整数值的映射；每次赋值会更新这个映射。
- **为什么 `repeat` 与 `while` 不一样？** `repeat` 次数只在开始时计算一次；
  `while` 每次迭代前都会重新计算条件。
- **零次和负数次数怎么办？** 零次不执行循环体，负数直接报错。
- **`repeat` 能否用现有语法模拟？** 可以，用一个不与用户变量冲突的临时计数变量。
  这个扩展主要是明确提供固定次数、一次求值的语义，不是声称提高了计算能力。
- **为什么没有类型系统？** 为控制项目范围，语言只操作整数；作业没有强制要求类型系统。
- **用了 AI 吗？** 根据实际情况诚实回答，说明它参与了哪些代码、解释和文字。

## 6. 报告与提交提醒

- 作业正文：普通学生最多 3 页；Extended 最多 4 页。完整语义可放附录，正文应解释关键规则。
- Extended 学生还要读一篇相关论文，写 2–3 段综述并联系本语言。课程建议的论文中，
  Midtgaard、Ramsey、Larsen 的 *Engineering Definitional Interpreters* 与解释器相关：
  [作者摘要](https://www.cs.tufts.edu/~nr/pubs/interps-abstract.html)、
  [论文 PDF](https://www.cs.tufts.edu/~nr/pubs/interps.pdf)。摘要讨论解释器的清晰性与
  性能，以及使用不同语义实现 Lua 子集。请亲自阅读并选择理解的一点，不要虚构阅读或实验。
- 报告第一页写可访问的 Git 仓库 URL 和要评分的 commit hash，并确认该 commit 已推送。
- 代码和报告必须按课程要求独立提交；AI 使用和合作情况如实披露。请按 Canvas 的实际
  截止时间和时区完成上传，不要只留下本地文件。
