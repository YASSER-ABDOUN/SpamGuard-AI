import nbformat
from nbclient import NotebookClient
from ml.dataset import ROOT

path = ROOT / "ml/notebooks/EDA.ipynb"
book = nbformat.read(path, as_version=4)
NotebookClient(book, timeout=240, kernel_name="python3").execute(cwd=str(ROOT))
nbformat.write(book, path)
print("Notebook executed")
