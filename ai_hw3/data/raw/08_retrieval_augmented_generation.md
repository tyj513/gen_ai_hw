# Retrieval-Augmented Generation (RAG)

## Definition

Retrieval-Augmented Generation (RAG) is a technique that enhances LLM outputs by retrieving relevant information from external knowledge bases before generating a response. Introduced by Lewis et al. (2020), RAG addresses key limitations of LLMs including knowledge cutoff dates, hallucination, and lack of domain-specific knowledge.

## RAG Architecture

The standard RAG pipeline consists of:

### 1. Indexing Phase (Offline)
- **Document Collection**: Gather relevant documents
- **Chunking**: Split documents into manageable pieces
- **Embedding**: Convert chunks into vector representations
- **Storage**: Store vectors in a vector database

### 2. Retrieval Phase (Online)
- **Query Embedding**: Convert user query to a vector
- **Similarity Search**: Find most similar chunks in the vector DB
- **Re-ranking**: Optionally re-rank retrieved results

### 3. Generation Phase (Online)
- **Context Assembly**: Combine retrieved chunks with the query
- **LLM Generation**: Generate response using the augmented prompt
- **Citation**: Attribute information to source documents

## Chunking Strategies

### Fixed-Size Chunking
Split text into chunks of fixed character/token count with overlap.
- **Pros**: Simple, predictable chunk sizes
- **Cons**: May split sentences or concepts mid-thought

### Semantic Chunking
Split at natural boundaries (paragraphs, sections, sentences).
- **Pros**: Preserves meaning within chunks
- **Cons**: Variable chunk sizes, may produce very large or small chunks

### Recursive Chunking
Hierarchically split using multiple delimiters (e.g., sections → paragraphs → sentences).
- **Pros**: Balanced approach
- **Cons**: More complex implementation

### Overlap
Adding overlap (e.g., 10-20% of chunk size) between consecutive chunks ensures that information at chunk boundaries is not lost.

## Embedding Models

Popular embedding models for RAG:
- **sentence-transformers**: Open-source, local execution, multiple languages
- **OpenAI text-embedding-3-small/large**: High quality, paid API
- **Cohere Embed**: Multilingual, designed for search
- **BGE (BAAI)**: Open-source, strong performance on benchmarks

## Vector Databases

| Database | Type | Key Features |
|----------|------|-------------|
| pgvector | SQL Extension | Metadata filtering, ACID transactions |
| ChromaDB | Embedded | Zero config, Python native |
| Pinecone | Cloud | Managed, scalable |
| Qdrant | Self-hosted/Cloud | High performance, rich filtering |
| FAISS | In-memory | Ultra-fast, no server needed |
| Weaviate | Self-hosted/Cloud | Hybrid search, GraphQL |

## Advanced RAG Techniques

### Hybrid Search
Combine dense vector search with sparse keyword search (BM25) for better retrieval.

### Re-ranking
Use a cross-encoder or specialized model to re-rank retrieved chunks by relevance.

### Query Transformation
- **Query Expansion**: Generate multiple versions of the query
- **HyDE**: Generate a hypothetical answer, then use it for retrieval
- **Step-back Prompting**: Abstract the query to a higher level

### Multi-hop RAG
For complex questions, perform multiple retrieval steps, using information from earlier retrievals to inform subsequent queries.

### Contextual Compression
Compress retrieved chunks to only include the most relevant information, reducing context window usage.

## RAG Prompt Design

A well-designed RAG prompt typically includes:

```
System: You are a helpful assistant. Answer questions based on the provided context.
If the context doesn't contain enough information, say so. Always cite your sources.

Context:
[Source 1: filename.pdf, Page 3]
{chunk_text_1}

[Source 2: article.md, Section: Introduction]
{chunk_text_2}

User: {question}
```

## RAG Evaluation Metrics

### Retrieval Quality
- **Precision@k**: Fraction of retrieved chunks that are relevant
- **Recall@k**: Fraction of relevant chunks that are retrieved
- **MRR**: Mean Reciprocal Rank of the first relevant result

### Generation Quality
- **Faithfulness**: Does the answer only use information from retrieved context?
- **Relevance**: Does the answer address the user's question?
- **Completeness**: Does the answer cover all aspects of the question?

## Common RAG Pitfalls

1. **Poor Chunking**: Chunks too large or too small
2. **Embedding Mismatch**: Using an embedding model not suited for the domain
3. **Insufficient Context**: top-k too small to capture relevant information
4. **Lost in the Middle**: LLMs may ignore information in the middle of long contexts
5. **Hallucination Despite Context**: Model may generate plausible but unsupported claims

## Best Practices

1. Choose chunk size based on your content type (300-500 tokens typical)
2. Use overlap (50-100 tokens) to avoid information loss
3. Include metadata (source, date, section) with each chunk
4. Instruct the LLM to cite sources and admit when information is insufficient
5. Evaluate retrieval quality separately from generation quality
6. Consider re-ranking for improved precision
7. Monitor and log retrieval results for continuous improvement

## References

- Lewis, P. et al. (2020). "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks." NeurIPS.
- Gao, Y. et al. (2024). "Retrieval-Augmented Generation for Large Language Models: A Survey." arXiv.
- Asai, A. et al. (2023). "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection." ICLR.
