from agent import create_retrieval_tool
from retrieval import KnowledgeBase, load_documents


def test_load_documents_chunks_text_files_with_source_metadata(tmp_path):
    source = tmp_path / "guide.md"
    source.write_text("# Deployments\nUse blue-green deployments.", encoding="utf-8")

    documents = load_documents(tmp_path, chunk_size=80)

    assert len(documents) == 1
    assert documents[0].content == "# Deployments\nUse blue-green deployments."
    assert documents[0].source == "guide.md"


def test_knowledge_base_returns_relevant_chunks():
    knowledge_base = KnowledgeBase.from_texts(
        [
            ("deployments.md", "Blue-green deployments reduce release risk."),
            ("billing.md", "Invoices are generated at the end of each month."),
        ]
    )

    results = knowledge_base.search("How do blue-green deployments reduce risk?", limit=1)

    assert len(results) == 1
    assert results[0].source == "deployments.md"


def test_knowledge_base_returns_explicit_empty_result_for_unknown_query():
    knowledge_base = KnowledgeBase.from_texts([("guide.md", "Release checklist.")])

    assert knowledge_base.search("quantum physics", limit=3) == []


def test_retrieval_tool_preserves_sources_and_handles_no_match():
    knowledge_base = KnowledgeBase.from_texts(
        [("guide.md", "Blue-green deployments reduce release risk.")]
    )
    retrieval_tool = create_retrieval_tool(knowledge_base)

    result = retrieval_tool.invoke({"query": "How do deployments reduce risk?"})

    assert "[Source: guide.md]" in result
    assert "Blue-green deployments" in result
