from langchain_community.document_loaders import PyPDFLoader


def load_pdf_documents(file_path: str):
    """
    Load PDF documents.
    """

    loader = PyPDFLoader(file_path)

    return loader.load()