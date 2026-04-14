from __future__ import annotations

import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from pdf_merge_app.core import PageSelectionError, get_pdf_page_count, merge_pdf_files


class PdfMergeApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("PDF 合并工具")
        self.root.geometry("980x560")
        self.file_items: list[dict[str, object]] = []

        self.output_dir_var = tk.StringVar()
        self.output_name_var = tk.StringVar(value="merged.pdf")
        self.status_var = tk.StringVar(value="请选择要合并的 PDF 文件。")

        self._build_ui()

    def _build_ui(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(1, weight=1)

        top_frame = ttk.Frame(self.root, padding=12)
        top_frame.grid(row=0, column=0, sticky="ew")
        top_frame.columnconfigure(3, weight=1)

        ttk.Button(top_frame, text="添加 PDF", command=self.add_pdfs).grid(row=0, column=0, padx=(0, 8))
        ttk.Button(top_frame, text="移除选中", command=self.remove_selected).grid(row=0, column=1, padx=(0, 8))
        ttk.Label(top_frame, text="双击列表项可快速选中。").grid(row=0, column=2, sticky="w")

        list_frame = ttk.Frame(self.root, padding=(12, 0, 12, 0))
        list_frame.grid(row=1, column=0, sticky="nsew")
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)

        columns = ("name", "pages", "selection")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=12, selectmode="browse")
        self.tree.heading("name", text="文件名")
        self.tree.heading("pages", text="总页数")
        self.tree.heading("selection", text="页码选择")
        self.tree.column("name", width=480, anchor="w")
        self.tree.column("pages", width=100, anchor="center")
        self.tree.column("selection", width=220, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        edit_frame = ttk.LabelFrame(self.root, text="当前文件设置", padding=12)
        edit_frame.grid(row=2, column=0, sticky="ew", padx=12, pady=(12, 0))
        edit_frame.columnconfigure(1, weight=1)

        ttk.Label(edit_frame, text="页码：").grid(row=0, column=0, sticky="w")
        self.page_entry_var = tk.StringVar()
        self.page_entry = ttk.Entry(edit_frame, textvariable=self.page_entry_var)
        self.page_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))
        self.page_entry.bind("<KeyRelease>", self.on_page_text_changed)
        ttk.Label(edit_frame, text="例如：1-3,5,8-10；留空表示全部页").grid(row=0, column=2, sticky="w")

        ttk.Button(edit_frame, text="上移", command=lambda: self.move_selected(-1)).grid(row=1, column=0, pady=(10, 0))
        ttk.Button(edit_frame, text="下移", command=lambda: self.move_selected(1)).grid(row=1, column=1, sticky="w", pady=(10, 0))

        bottom_frame = ttk.LabelFrame(self.root, text="输出设置", padding=12)
        bottom_frame.grid(row=3, column=0, sticky="ew", padx=12, pady=12)
        bottom_frame.columnconfigure(1, weight=1)

        ttk.Label(bottom_frame, text="输出文件夹：").grid(row=0, column=0, sticky="w")
        ttk.Entry(bottom_frame, textvariable=self.output_dir_var).grid(row=0, column=1, sticky="ew", padx=(0, 8))
        ttk.Button(bottom_frame, text="选择文件夹", command=self.choose_output_dir).grid(row=0, column=2)

        ttk.Label(bottom_frame, text="输出文件名：").grid(row=1, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(bottom_frame, textvariable=self.output_name_var).grid(row=1, column=1, sticky="ew", padx=(0, 8), pady=(10, 0))
        ttk.Button(bottom_frame, text="开始合并", command=self.merge_files).grid(row=1, column=2, pady=(10, 0))

        ttk.Label(bottom_frame, textvariable=self.status_var, foreground="#1f2937").grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(12, 0)
        )

    def add_pdfs(self) -> None:
        file_paths = filedialog.askopenfilenames(
            title="选择 PDF 文件",
            filetypes=[("PDF 文件", "*.pdf")],
        )
        if not file_paths:
            return

        for file_path in file_paths:
            path = Path(file_path)
            if any(item["path"] == path for item in self.file_items):
                continue

            try:
                total_pages = get_pdf_page_count(path)
            except Exception as exc:  # noqa: BLE001
                messagebox.showerror("读取失败", f"无法读取文件：\n{path}\n\n原因：{exc}")
                continue

            self.file_items.append(
                {
                    "path": path,
                    "name": path.name,
                    "total_pages": total_pages,
                    "pages": "",
                }
            )

        self.refresh_tree()
        self.status_var.set(f"已加载 {len(self.file_items)} 个 PDF 文件。")

    def remove_selected(self) -> None:
        index = self.get_selected_index()
        if index is None:
            return

        del self.file_items[index]
        self.refresh_tree()
        self.page_entry_var.set("")
        self.status_var.set("已移除选中的 PDF 文件。")

    def move_selected(self, offset: int) -> None:
        index = self.get_selected_index()
        if index is None:
            return

        target = index + offset
        if target < 0 or target >= len(self.file_items):
            return

        self.file_items[index], self.file_items[target] = self.file_items[target], self.file_items[index]
        self.refresh_tree(selected_index=target)
        self.status_var.set("已调整合并顺序。")

    def choose_output_dir(self) -> None:
        folder = filedialog.askdirectory(title="选择输出文件夹")
        if folder:
            self.output_dir_var.set(folder)

    def merge_files(self) -> None:
        if not self.file_items:
            messagebox.showwarning("缺少文件", "请先添加至少一个 PDF 文件。")
            return

        output_dir = self.output_dir_var.get().strip()
        if not output_dir:
            messagebox.showwarning("缺少输出文件夹", "请选择输出文件夹。")
            return

        output_name = self.output_name_var.get().strip()
        if not output_name:
            messagebox.showwarning("缺少输出文件名", "请输入输出文件名。")
            return

        if not output_name.lower().endswith(".pdf"):
            output_name += ".pdf"
            self.output_name_var.set(output_name)

        output_path = Path(output_dir) / output_name

        try:
            merge_pdf_files(
                [
                    {"path": item["path"], "pages": item["pages"]}
                    for item in self.file_items
                ],
                output_path,
            )
        except PageSelectionError as exc:
            messagebox.showerror("页码错误", str(exc))
            self.status_var.set("合并失败：页码设置有误。")
            return
        except Exception as exc:  # noqa: BLE001
            messagebox.showerror("合并失败", f"保存失败：{exc}")
            self.status_var.set("合并失败。")
            return

        messagebox.showinfo("合并成功", f"文件已生成：\n{output_path}")
        self.status_var.set(f"合并成功：{output_path}")

    def refresh_tree(self, selected_index: int | None = None) -> None:
        for item_id in self.tree.get_children():
            self.tree.delete(item_id)

        for index, item in enumerate(self.file_items):
            self.tree.insert(
                "",
                "end",
                iid=str(index),
                values=(item["name"], item["total_pages"], item["pages"] or "全部页"),
            )

        if selected_index is not None and 0 <= selected_index < len(self.file_items):
            self.tree.selection_set(str(selected_index))
            self.tree.focus(str(selected_index))
        elif self.file_items:
            self.tree.selection_set("0")
            self.tree.focus("0")

        self.on_tree_select()

    def get_selected_index(self) -> int | None:
        selection = self.tree.selection()
        if not selection:
            return None
        return int(selection[0])

    def on_tree_select(self, _event: object | None = None) -> None:
        index = self.get_selected_index()
        if index is None:
            self.page_entry_var.set("")
            return

        self.page_entry_var.set(str(self.file_items[index]["pages"]))

    def on_page_text_changed(self, _event: object) -> None:
        index = self.get_selected_index()
        if index is None:
            return

        self.file_items[index]["pages"] = self.page_entry_var.get()
        self.tree.set(str(index), "selection", self.page_entry_var.get() or "全部页")


def main() -> None:
    root = tk.Tk()
    style = ttk.Style()
    if "clam" in style.theme_names():
        style.theme_use("clam")
    PdfMergeApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
