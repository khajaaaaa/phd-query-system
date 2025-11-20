# Multi-Source Query System for Product Catalog

## Project Overview

This project implements a system that queries both structured data (CSV files) and unstructured data (markdown reviews) to answer business questions about a furniture product catalog. The main focus is on:
    Multi-hop queries (e.g. product → assemblies → parts → suppliers)

    Traceability (showing how each answer is derived step-by-step)

## Project Structure

```
snt-phd-test-9f3a7/
├── data/
│   ├── products.csv
│   ├── assemblies.csv
│   ├── parts.csv
│   ├── suppliers.csv
│   ├── part_supplier_mapping.csv
│   └── product_reviews/
│       └── *.md (10 review files)
├── src/
│   ├── query_system.py                      # Main implementation
│   ├── data_exploration.ipynb               # Phase 1: Basic exploration
│   ├── data_exploration_with_graphs.ipynb   # Phase 1: With visualizations
│   ├── implementation_QuerySystem.ipynb     # Phase 3: Demonstration
│   ├── Archi_design.md                      # Phase 2: Architecture document
│   
└── README.md                               
```

## Solution Overview

### Phase 1: Data Exploration
Explored the dataset to understand structure and relationships:
- 10 furniture products (Stockholm Chair, Malmö Desk, etc.)
- 64 assemblies connecting products to parts
- 88 parts with detailed specifications
- 20 global suppliers across 16 countries
- 10 product review files with customer feedback

**Key Finding:** Clear Bill of Materials (BOM) hierarchy that works well with pandas DataFrames.

### Phase 2: Architecture Design
Designed a simple, pragmatic system with three layers:
- **Data Layer:** Loads CSV files into pandas DataFrames and markdown reviews into memory
- **Query Layer:** Handles structured queries (joins) and unstructured searches (text matching)
- **Interface:** Single `QuerySystem` class with methods for different query types

**Design Decision:** Used pandas instead of a database because the dataset is small and fits entirely in memory.

### Phase 3: Implementation
Implemented `QuerySystem` class with the following capabilities:
- Simple queries: List all products
- Text search: Find product reviews
- Multi-hop queries: Trace through Products → Assemblies → Parts → Suppliers
- Full traceability: Every query returns execution steps


## System Capabilities

✅ **Multi-hop queries** - Traces through 4 tables: Products → Assemblies → Parts → Suppliers  
✅ **Text search** - Finds product reviews by name with normalization  
✅ **Traceability** - Every query shows execution steps  
✅ **Hybrid queries** - Combines structured and unstructured data  
✅ **Fast execution** - All queries run in <1 second  

## Architecture Highlights

**Why pandas?**
- Dataset is small (10 products, 88 parts, 20 suppliers)
- All data fits in memory (~1MB total)
- Pandas joins are simple and fast
- No database setup needed

**Why simple text search?**
- Only 10 review files (~3KB each)
- Keyword matching sufficient for demonstration
- Can upgrade to embeddings later if needed


## Design Decisions & Trade-offs

**Alternatives Considered:**
- SQL Database → Rejected (overhead not justified for this size)
- Graph Database → Rejected (pandas handles relationships well)
- Vector embeddings for reviews → Deferred (simple search works for now)

**Trade-offs:**
- Simplicity over scalability (acceptable for this dataset)
- Keyword search over semantic search (faster implementation)
- In-memory over persistent storage (no need for persistence)

## Key Findings from Exploration

- Products have 5-9 assemblies each
- Every part has exactly 2 supplier options (redundancy)
- Suppliers are globally distributed (16 countries)
- Reviews contain rich qualitative data (ratings, pros/cons, feedback)
- Data quality is high (no missing values in key fields)

## AI Assistance Disclosure

Claude was used to help refine some of the phrasing and structure of this README. The data exploration, architecture design, and QuerySystem implementation were carried out based on the given dataset and exercise requirements.


## Future Improvements

If continuing past the checkpoint:
1. Add semantic search using embeddings for better review matching
2. Implement cost analysis queries using supplier pricing data
3. Add caching for frequently-run queries
4. Create supply chain network visualizations
5. Build a web interface for non-technical users


## Contact

For questions about this implementation, please refer to the notebooks and architecture document for detailed explanations of design decisions and implementation details.

---
