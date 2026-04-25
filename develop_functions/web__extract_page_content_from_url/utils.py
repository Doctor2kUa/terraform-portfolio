from typing import cast

import httpx
from bs4 import BeautifulSoup
from bs4.element import Tag
from fake_useragent import UserAgent
from http_request_managers.httpx_manager_setup import httpx_manager
from http_request_managers.utils.http_info import HTTPMethod
from langchain_community.document_loaders import AsyncHtmlLoader
from langchain_core.documents import Document


def get_default_headers() -> dict:
    return {
        "User-Agent": UserAgent().random,
        "Accept": "*/*",
        "Accept-Language": "en-US,en;q=0.9,ru;q=0.8",
    }


async def get_page_html(page_url: str) -> httpx.Response:
    return await httpx_manager.async_request(
        url=page_url,
        method=HTTPMethod.GET,
        headers=get_default_headers(),
    )


def clear_html(docs_list: list[Document]) -> list[Document]:
    """Extract the body content, rm nav, footer and other unimportant tags"""
    result_docs = []
    for doc in docs_list:
        full_page_html = doc.page_content
        if not doc.page_content:
            result_docs.append(Document(page_content=""))
            continue

        soup = BeautifulSoup(full_page_html, "lxml")
        title = soup.title.string if soup.title else None
        description_tag = soup.find("meta", attrs={"name": "description"})
        description = (
            description_tag["content"]  # type: ignore[index]
            if description_tag and "content" in description_tag.attrs  # type: ignore[union-attr]
            else None
        )

        body = cast(Tag, soup.body)
        if body:
            # Remove unwanted tags
            for tag_name in ["footer", "nav", "style", "script", "noscript"]:
                for tag in body.find_all(tag_name):
                    tag.decompose()

            # Strip attributes from the majority of tags
            for tag in body.find_all(True):
                if tag.name == "a" and "href" in tag.attrs:
                    allowed_attrs = ["href"]
                elif tag.name == "img" and "src" in tag.attrs:
                    allowed_attrs = ["src", "alt"]
                else:
                    allowed_attrs = []  # Clear all other attributes
                tag.attrs = {
                    key: value
                    for key, value in tag.attrs.items()
                    if key in allowed_attrs
                }

            body_content = f"Page title: {title}\n\nPage description: {description}\n\n{body!s}"  # type: ignore[assignment]
            result_docs.append(Document(page_content=body_content))
        else:
            result_docs.append(Document(page_content=""))

    return result_docs


async def extract_n_clear_page_html(
    page_url: str,
    should_clear_html: bool = True,
) -> str:
    # TODO: remake to AsyncChromiumLoader
    # NOTE: The AsyncChromiumLoader uses Playwright to launch a Chromium instance,
    # which can handle JavaScript rendering and more complex web interactions - this will increase the percentage
    # of successful page extractions
    # BUT you can also use AsyncHtmlLoader in case AsyncChromiumLoader works slow or overloads the system

    # ------------------------------ AsyncChromiumLoader ----------------------------------------
    # # Load HTML
    # loader = AsyncChromiumLoader([page_url])
    # html = loader.load()
    #
    # # Transform
    # page_transformer = BeautifulSoupTransformer()
    # docs_transformed = page_transformer.transform_documents(html)
    #
    # return '\n'.join([doc_transformed.page_content for doc_transformed in docs_transformed])
    # ----------------------------------------------------------------------------------------------

    headers = get_default_headers()
    loader = AsyncHtmlLoader([page_url], header_template=headers)
    pages_html = loader.load()
    if not pages_html or not pages_html[0].page_content:
        # try to extract content by native tools
        try:
            page_res = await get_page_html(page_url)
            pages_html = [Document(page_content=page_res.text)]
        except Exception:
            pass

    documents = pages_html
    if should_clear_html:
        documents = clear_html(documents)
    return "\n".join([doc.page_content for doc in documents])
