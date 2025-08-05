# Property Red - Architecture & Process Flow

## High-Level Process Flow

```mermaid
graph TB
    subgraph "Data Collection Layer"
        A[Property24 Website] -->|Web Scraping| B[Property24Scraper]
        B --> C[Playwright Browser]
        C -->|JavaScript Rendering| D[HTML Content]
    end

    subgraph "Data Extraction Layer"
        D --> E[DataExtractor]
        E --> F[Property Details]
        E --> G[Complex Identification]
        E --> H[Cost Analysis]
        E --> I[Location Data]
    end

    subgraph "Storage Layer"
        F --> J[PropertyDataStorage]
        G --> J
        H --> J
        I --> J
        J --> K[(SQLite DB)]
        J --> L[CSV Files]
        J --> M[JSON Files]
    end

    subgraph "Analysis Layer"
        K --> N[ROI Calculator]
        N --> O[True Yield Analysis]
        N --> P[Complex Benchmarking]
        N --> Q[Investment Opportunities]
    end

    subgraph "Output Layer"
        O --> R[Excel Reports]
        P --> R
        Q --> R
        R --> S[Investment Decisions]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style S fill:#9f9,stroke:#333,stroke-width:2px
```

## Detailed Component Breakdown

### 1. Data Collection Components

```mermaid
graph LR
    subgraph "Property24Scraper"
        A1[init_browser] --> A2[Playwright Setup]
        A3[scrape_property] --> A4[Navigate to URL]
        A4 --> A5[Wait for JS]
        A5 --> A6[Extract HTML]
        A6 --> A7[Parse with BeautifulSoup]
        
        A8[scrape_search_results] --> A9[Paginate Results]
        A9 --> A10[Extract Property URLs]
        A10 --> A11[Rate Limiting]
    end
```

### 2. Data Extraction Pipeline

```mermaid
graph TD
    subgraph "DataExtractor"
        B1[extract_all_data] --> B2[Price Extraction]
        B1 --> B3[Property Features]
        B1 --> B4[Location Info]
        B1 --> B5[Cost Analysis]
        B1 --> B6[Complex Detection]
        
        B6 --> B7{Complex Found?}
        B7 -->|Yes| B8[Extract Name]
        B7 -->|No| B9[Pattern Matching]
        B9 --> B10[Image Similarity]
        B9 --> B11[Description Analysis]
        
        B2 --> B12[Clean & Normalize]
        B3 --> B12
        B4 --> B12
        B5 --> B12
        B8 --> B12
        B11 --> B12
    end
```

### 3. Complex Identification Logic

```mermaid
graph TD
    subgraph "Complex Identification"
        C1[Property Description] --> C2{Contains Keywords?}
        C2 -->|Yes| C3[Extract Complex Name]
        C2 -->|No| C4[Check Address]
        
        C4 --> C5{Complex in Address?}
        C5 -->|Yes| C3
        C5 -->|No| C6[Pattern Analysis]
        
        C6 --> C7[Regex Patterns]
        C7 --> C8["in [Name] complex"]
        C7 --> C9["[Name] Estate"]
        C7 --> C10[Capitalized Phrases]
        
        C3 --> C11[Validate & Clean]
        C8 --> C11
        C9 --> C11
        C10 --> C11
        
        C11 --> C12[Store Complex Info]
    end
```

### 4. ROI Calculation Process

```mermaid
graph LR
    subgraph "ROI Calculator"
        D1[Property Data] --> D2[Base Calculations]
        D2 --> D3[Annual Rental]
        D2 --> D4[Annual Costs]
        
        D3 --> D5[Gross Yield]
        D4 --> D6[Net Income]
        D6 --> D7[Net Yield]
        
        D4 --> D8[Capitalize Costs]
        D8 --> D9[Effective Price]
        D9 --> D10[True Yield]
        
        D5 --> D11[Compare]
        D7 --> D11
        D10 --> D11
        D11 --> D12[Investment Score]
    end
```

### 5. Data Storage Architecture

```mermaid
graph TD
    subgraph "Storage System"
        E1[Incoming Data] --> E2{Data Type}
        
        E2 -->|Property| E3[Properties Table]
        E2 -->|Complex| E4[Complex Features]
        E2 -->|Amenities| E5[Amenities Table]
        E2 -->|Images| E6[Images Table]
        
        E3 --> E7[(SQLite DB)]
        E4 --> E7
        E5 --> E7
        E6 --> E7
        
        E1 --> E8[Flatten Data]
        E8 --> E9[CSV Export]
        
        E1 --> E10[JSON Serialization]
        E10 --> E11[Individual Files]
    end
```

### 6. Investment Analysis Flow

```mermaid
graph TD
    subgraph "Investment Analysis"
        F1[All Properties] --> F2{Same Complex?}
        F2 -->|Yes| F3[Group Properties]
        F3 --> F4[Calculate Benchmarks]
        
        F4 --> F5[Avg Price/sqm]
        F4 --> F6[Avg Rental Yield]
        F4 --> F7[Cost Variations]
        
        F5 --> F8[Find Outliers]
        F6 --> F8
        F7 --> F8
        
        F8 --> F9{Below Benchmark?}
        F9 -->|Yes| F10[Flag Opportunity]
        F9 -->|No| F11[Skip]
        
        F10 --> F12[Calculate True ROI]
        F12 --> F13[Rank Opportunities]
        F13 --> F14[Export Report]
    end
```

### 7. Error Handling & Reliability

```mermaid
graph LR
    subgraph "Error Handling"
        G1[Request] --> G2{Success?}
        G2 -->|No| G3[Retry Logic]
        G3 --> G4[Exponential Backoff]
        G4 --> G5{Max Retries?}
        G5 -->|No| G1
        G5 -->|Yes| G6[Log Error]
        
        G2 -->|Yes| G7[Rate Limit Check]
        G7 --> G8[Wait if Needed]
        G8 --> G9[Continue]
    end
```

## Key Innovation Points

```mermaid
mindmap
  root((Property Red))
    Data Collection
      JavaScript Rendering
      Dynamic Content Handling
      Rate Limiting
    Complex Detection
      Pattern Recognition
      Description Mining
      Address Analysis
      Image Clustering Ready
    Cost Analysis
      Rates & Levies
      Effective Purchase Price
      True Yield Calculation
    Market Intelligence
      Complex Benchmarking
      Outlier Detection
      Arbitrage Identification
    Storage
      Multi-format Output
      Relational Structure
      Time-series Ready
```

## Data Flow Summary

```mermaid
sequenceDiagram
    participant W as Property24 Website
    participant S as Scraper
    participant E as Extractor
    participant D as Database
    participant A as Analyzer
    participant U as User

    U->>S: Start scraping
    S->>W: Request property page
    W->>S: Return HTML + JS
    S->>S: Render JavaScript
    S->>E: Pass HTML content
    E->>E: Extract all fields
    E->>E: Identify complex
    E->>D: Store property data
    D->>A: Provide data for analysis
    A->>A: Calculate ROI metrics
    A->>A: Find opportunities
    A->>U: Generate report
```

This architecture enables:
1. **Information Arbitrage**: Finding data others can't access
2. **True Cost Analysis**: Including all ongoing costs in ROI
3. **Complex-Level Intelligence**: Comparing within developments
4. **Scalable Data Collection**: Rate-limited, reliable scraping
5. **Investment Insights**: Automated opportunity identification