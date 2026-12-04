# PDF-merger

A small command-line tool that merges several PDF files into a single PDF, one after the other, in the order you list them in a JSON file.

## Requirements

- Python 3.10 or later
- [pypdf](https://pypi.org/project/pypdf/), listed in `requirements.txt`

## Installation

```bash
git clone https://github.com/lionelgendebien/PDF-merger.git
cd PDF-merger
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Usage

### 1. Add your PDF files

Put the PDF files you want to merge in the `inputs/` folder. Files can also stay anywhere else on disk if you list them with their absolute path.

### 2. Edit `files.json`

The `files.json` in the repository is a template with placeholder names:

```json
{
  "output": "output/[merged_file_name].pdf",
  "files": [
    "inputs/[file1_name].pdf",
    "inputs/[file2_name].pdf",
    "inputs/[file3_name].pdf"
  ]
}
```

Before running the tool, replace each placeholder, brackets included, with a real file name:

- under `files`, put the names of your PDFs in `inputs/`, in the order you want them merged. Add or remove lines to match the number of files, and keep a comma between entries but none after the last one;
- under `output`, put the name you want for the merged PDF.

For example:

```json
{
  "output": "output/merged.pdf",
  "files": [
    "inputs/first.pdf",
    "inputs/second.pdf",
    "/absolute/path/to/third.pdf"
  ]
}
```

If you forget to replace a placeholder, the tool stops with `File(s) not found` and shows the path it could not find.

- `files` (required): the PDFs to merge. The merged document follows this order.
- `output` (optional): where to write the result. If it is missing, the tool writes `merged.pdf` in the folder you run the command from.
- Relative paths are resolved from the folder that contains the JSON file, not from the folder you run the command from.

A plain list is also accepted:

```json
["inputs/first.pdf", "inputs/second.pdf"]
```

### 3. Run the tool

```bash
.venv/bin/python merge_pdfs.py
```

Without arguments, the tool reads the `files.json` that sits next to `merge_pdfs.py`. You can also pass another list, and set the output file with `-o`, which overrides the `output` key in the JSON:

```bash
.venv/bin/python merge_pdfs.py my_list.json
.venv/bin/python merge_pdfs.py my_list.json -o output/result.pdf
```

If you prefer to type `python` instead of `.venv/bin/python`, activate the environment first:

```bash
source .venv/bin/activate
python merge_pdfs.py
```

Example output:

```
Merging 3 file(s):
  + /home/user/PDF-merger/inputs/first.pdf (1 page(s))
  + /home/user/PDF-merger/inputs/second.pdf (2 page(s))
  + /absolute/path/to/third.pdf (1 page(s))
OK: /home/user/PDF-merger/output/merged.pdf (4 pages)
```

The output folder is created if it does not exist, and an existing output file is overwritten.

## Errors

The tool stops with exit code `1` and writes nothing when:

- one of the listed files does not exist (all missing files are listed);
- the JSON is invalid, or `files` is missing or empty;
- the output file is also one of the input files;
- a PDF is corrupted or protected by a password.

| Message | Fix |
| --- | --- |
| `ModuleNotFoundError: No module named 'pypdf'` | Run the tool with `.venv/bin/python`, or install the requirements (see Installation). |
| `File(s) not found` | Check the paths in `files.json`. Relative paths start from the JSON file's folder. |
| `Invalid JSON` | Fix the JSON syntax, for example a missing comma or quote. |

## Privacy

The contents of `inputs/` and `output/` are listed in `.gitignore`, so your documents are never committed to the repository.
