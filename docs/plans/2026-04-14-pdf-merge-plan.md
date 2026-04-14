# PDF Merge Tool Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a local Python desktop tool that lets users select multiple PDFs, choose page ranges per file, reorder inputs, and save the merged output to a selected folder.

**Architecture:** Keep PDF behavior in a small core module and keep `tkinter` focused on UI state and event wiring. Validate page expressions before writing output so the UI can report precise file-level errors.

**Tech Stack:** Python, tkinter, pypdf, pytest

---

### Task 1: Create failing tests for page selection parsing

**Files:**
- Create: `tests/test_core.py`
- Create: `pdf_merge_app/core.py`

**Step 1: Write the failing test**

```python
def test_parse_page_selection_supports_ranges_and_single_pages():
    assert parse_page_selection("1-3,5,8-9", 10) == [0, 1, 2, 4, 7, 8]
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_core.py::test_parse_page_selection_supports_ranges_and_single_pages -v`
Expected: FAIL because `parse_page_selection` does not exist yet.

**Step 3: Write minimal implementation**

Add `parse_page_selection` in `pdf_merge_app/core.py`.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_core.py::test_parse_page_selection_supports_ranges_and_single_pages -v`
Expected: PASS

### Task 2: Add failing tests for invalid page input

**Files:**
- Modify: `tests/test_core.py`
- Modify: `pdf_merge_app/core.py`

**Step 1: Write the failing test**

```python
def test_parse_page_selection_rejects_duplicates():
    with pytest.raises(PageSelectionError):
        parse_page_selection("1,1", 5)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_core.py::test_parse_page_selection_rejects_duplicates -v`
Expected: FAIL with missing validation.

**Step 3: Write minimal implementation**

Add duplicate and bounds validation.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_core.py::test_parse_page_selection_rejects_duplicates -v`
Expected: PASS

### Task 3: Create failing merge test

**Files:**
- Modify: `tests/test_core.py`
- Modify: `pdf_merge_app/core.py`

**Step 1: Write the failing test**

```python
def test_merge_pdfs_writes_pages_in_selected_order(tmp_path):
    ...
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_core.py::test_merge_pdfs_writes_pages_in_selected_order -v`
Expected: FAIL because merge logic does not exist yet.

**Step 3: Write minimal implementation**

Add `merge_pdf_files`.

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_core.py::test_merge_pdfs_writes_pages_in_selected_order -v`
Expected: PASS

### Task 4: Build the tkinter UI

**Files:**
- Create: `app.py`

**Step 1: Add the UI shell**

Create buttons, file rows, output folder selector, output name field, status area.

**Step 2: Wire file loading**

Read page count through `pdf_merge_app/core.py`.

**Step 3: Wire reorder and merge actions**

Move selected rows and call merge logic.

**Step 4: Manual verification**

Run: `python app.py`
Expected: window opens and merge flow works locally.

### Task 5: Package project metadata

**Files:**
- Create: `requirements.txt`
- Create: `README.md`

**Step 1: Add runtime dependency**

Add `pypdf`.

**Step 2: Add usage notes**

Document install and launch commands.

**Step 3: Run tests**

Run: `pytest -q`
Expected: PASS
