---
name: shadcn-ui
description: "shadcn/ui component library: install, customize, Radix primitives, Tailwind styling."
tags: [ui, shadcn, radix, tailwind, react, components, design-system, frontend]
---

# shadcn/ui

基于 Radix UI + Tailwind CSS 的无头组件库，组件代码直接复制到项目里，完全可定制。

## 初始化

```bash
# 新项目（Vite + React）
npm create vite@latest my-app -- --template react-ts
cd my-app
npm install

# 初始化 shadcn
npx shadcn@latest init
# 选择: style=Default, base color=Slate, CSS variables=yes
```

## 添加组件

```bash
npx shadcn@latest add button
npx shadcn@latest add card dialog input select
npx shadcn@latest add table data-table  # 带过滤/排序的数据表
npx shadcn@latest add chart             # recharts 封装
```

组件代码会复制到 `src/components/ui/`，可以直接修改。

## 常用组件用法

```tsx
import { Button } from '@/components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Dialog, DialogContent, DialogTrigger } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'

// Button variants
<Button variant="default">默认</Button>
<Button variant="destructive">删除</Button>
<Button variant="outline">边框</Button>
<Button variant="ghost">幽灵</Button>
<Button size="sm" | "lg" | "icon">

// Card
<Card>
  <CardHeader>
    <CardTitle>标题</CardTitle>
  </CardHeader>
  <CardContent>内容</CardContent>
</Card>

// Dialog
<Dialog>
  <DialogTrigger asChild>
    <Button>打开</Button>
  </DialogTrigger>
  <DialogContent>...</DialogContent>
</Dialog>
```

## 主题定制（CSS 变量）

```css
/* src/index.css */
:root {
  --background: 0 0% 100%;
  --foreground: 222.2 84% 4.9%;
  --primary: 221.2 83.2% 53.3%;       /* 主色 */
  --primary-foreground: 210 40% 98%;
  --accent: 210 40% 96.1%;
  --radius: 0.5rem;                    /* 圆角 */
}
.dark {
  --background: 222.2 84% 4.9%;
  --foreground: 210 40% 98%;
}
```

使用 https://ui.shadcn.com/themes 可视化选色，直接复制 CSS 变量。

## Tailwind 类名扩展组件

```tsx
import { cn } from '@/lib/utils'

// cn 是 clsx + tailwind-merge 的封装
<Button className={cn('w-full', isLoading && 'opacity-50')} />

// 扩展 Card 样式
<Card className="border-0 shadow-xl bg-gradient-to-br from-slate-900 to-slate-800">
```

## 常用布局模式

```tsx
// 响应式网格
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">

// 侧边栏布局
<div className="flex h-screen">
  <aside className="w-64 border-r p-4">侧边栏</aside>
  <main className="flex-1 overflow-auto p-6">内容</main>
</div>

// 居中容器
<div className="max-w-4xl mx-auto px-4 py-8">

// Stack（纵向间距）
<div className="flex flex-col gap-4">
```

## 暗色模式

```tsx
// 用 next-themes 或自己管理 class
import { ThemeProvider } from 'next-themes'

<ThemeProvider attribute="class" defaultTheme="dark">
  <App />
</ThemeProvider>

// 切换
import { useTheme } from 'next-themes'
const { theme, setTheme } = useTheme()
setTheme(theme === 'dark' ? 'light' : 'dark')
```

## Pitfalls

- shadcn 不是 npm 包，是代码生成工具，组件在你的项目里，可以随意改
- `cn()` 函数来自 `@/lib/utils`，用 `tailwind-merge` 解决类名冲突
- 需要 Tailwind CSS v3+，v4 配置略有不同
- Radix UI 的组件默认无样式，shadcn 只是加了 Tailwind 样式层
- 字体建议用 `next/font` 或 `@fontsource`，避免 FOUT
