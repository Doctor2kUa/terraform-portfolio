from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_string_up_to_limit(
    text: str,
    limit: int,
) -> list[str]:
    if len(text) <= limit:
        return [text]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=limit,
        chunk_overlap=0,
    )
    return splitter.split_text(text)
