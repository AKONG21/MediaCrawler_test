# Design Document

## Overview

This design implements a GitHub Actions-based automated crawling solution for the Douyin platform. The system extends the existing MediaCrawler architecture with GitHub Actions automation capabilities, providing scheduled data extraction with multi-format output support, cookie rotation management, and platform-specific configuration handling.

The solution follows a two-phase approach: first exporting data to JSON format, then importing to database in a separate step. This design ensures data integrity and allows for flexible processing workflows.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    A[GitHub Actions Scheduler] --> B[Douyin Crawler Workflow]
    B --> C[Configuration Manager]
    C --> D[Cookie Manager]
    D --> E[Douyin Client]
    E --> F[Data Extractor]
    F --> G[JSON Exporter]
    G --> H[Artifact Storage]
    H --> I[Database Import Script]
    I --> J[Database Storage]
    
    K[GitHub Secrets] --> D
    L[Actions Config] --> C
    M[Base Config] --> C
```

### Branch Strategy

- **main branch**: Core codebase and stable releases
- **douyin-crawler branch**: Dedicated branch for Douyin crawling automation
- **Isolation**: Platform-specific changes isolated from main branch

### Configuration Architecture

```mermaid
graph LR
    A[base_config.py] --> B[actions_config.py]
    B --> C[GitHub Actions Environment]
    D[GitHub Secrets] --> C
    E[Environment Variables] --> C
```

## Components and Interfaces

### 1. Configuration Manager

**Purpose**: Handle configuration inheritance and GitHub Actions-specific overrides

**Key Components**:
- `config/actions_config.py`: GitHub Actions configuration template
- Configuration inheritance from `base_config.py`
- Environment-specific parameter overrides

**Interface**:
```python
class ActionsConfigManager:
    def load_config(self) -> Dict[str, Any]
    def validate_github_actions_env(self) -> bool
    def apply_actions_overrides(self) -> None
```

**Configuration Overrides**:
- `PLATFORM = "dy"`
- `CRAWLER_TYPE = "creator"`
- `HEADLESS = True`
- `ENABLE_CDP_MODE = False`
- `SAVE_DATA_OPTION = "json"`

### 2. Cookie Management System

**Purpose**: Manage multiple cookies with rotation and validation

**Key Components**:
- Cookie pool management
- Automatic validation and rotation
- GitHub Secrets integration
- Encryption/decryption handling

**Interface**:
```python
class CookieManager:
    def load_cookies_from_secrets(self) -> List[str]
    def validate_cookie(self, cookie: str) -> bool
    def rotate_cookie(self) -> str
    def mark_cookie_invalid(self, cookie: str) -> None
    def encrypt_cookie(self, cookie: str) -> str
    def decrypt_cookie(self, encrypted_cookie: str) -> str
```

**Cookie Storage Format**:
```json
{
  "cookies": [
    "encrypted_cookie_1",
    "encrypted_cookie_2",
    "encrypted_cookie_3"
  ],
  "rotation_index": 0,
  "invalid_cookies": []
}
```

### 3. Data Extraction Engine

**Purpose**: Extract specific creator data fields from Douyin

**Key Components**:
- Field configuration management
- Data validation and filtering
- Creator-specific data extraction

**Interface**:
```python
class DouyinDataExtractor:
    def extract_creator_data(self, user_id: str) -> Dict[str, Any]
    def validate_extracted_data(self, data: Dict) -> bool
    def filter_fields(self, data: Dict) -> Dict[str, Any]
```

**Field Configuration**:
```python
DY_CREATOR_FIELDS = {
    "user_id": "用户ID",
    "nickname": "昵称", 
    "gender": "性别",
    "desc": "个人描述",
    "follows": "关注数",
    "fans": "粉丝数",
    "interaction": "获赞数",
    "videos_count": "作品数"
}
```

### 4. Multi-Format Output System

**Purpose**: Handle data export in multiple formats with two-phase processing

**Phase 1 - JSON Export**:
```python
class JSONExporter:
    def export_to_json(self, data: List[Dict]) -> str
    def validate_json_output(self, file_path: str) -> bool
    def create_artifacts(self, json_files: List[str]) -> None
```

**Phase 2 - Database Import**:
```python
class DatabaseImporter:
    def import_from_json(self, json_file_path: str) -> None
    def deduplicate_data(self, data: List[Dict]) -> List[Dict]
    def validate_before_import(self, data: Dict) -> bool
```

### 5. GitHub Actions Workflow Engine

**Purpose**: Orchestrate the entire crawling process

**Key Components**:
- Workflow scheduling and execution
- Environment setup and validation
- Error handling and notifications
- Artifact management

**Workflow Structure**:
```yaml
name: Douyin Creator Crawler
on:
  schedule:
    - cron: '0 */6 * * *'  # Every 6 hours
  workflow_dispatch:

jobs:
  crawl-douyin-creators:
    runs-on: ubuntu-latest
    steps:
      - name: Setup Environment
      - name: Install Dependencies  
      - name: Run Crawler
      - name: Upload Artifacts
      - name: Import to Database
      - name: Cleanup
```

## Data Models

### Creator Data Model

```python
@dataclass
class DouyinCreatorData:
    user_id: str
    nickname: str
    gender: Optional[str]
    desc: Optional[str]
    follows: int
    fans: int
    interaction: int
    videos_count: int
    crawl_timestamp: datetime
    data_source: str = "douyin_actions"
```

### Cookie Model

```python
@dataclass
class CookieInfo:
    cookie_value: str
    is_valid: bool
    last_validated: datetime
    usage_count: int
    error_count: int
```

### Workflow Execution Model

```python
@dataclass
class WorkflowExecution:
    execution_id: str
    start_time: datetime
    end_time: Optional[datetime]
    status: str  # running, completed, failed
    records_processed: int
    errors: List[str]
    artifacts_created: List[str]
```

## Error Handling

### Error Categories

1. **Configuration Errors**
   - Invalid configuration parameters
   - Missing GitHub Secrets
   - Environment setup failures

2. **Authentication Errors**
   - Cookie validation failures
   - All cookies exhausted
   - Login state issues

3. **Data Extraction Errors**
   - Network connectivity issues
   - Rate limiting
   - Data validation failures

4. **Storage Errors**
   - JSON export failures
   - Database connection issues
   - Artifact upload failures

### Error Handling Strategy

```python
class ErrorHandler:
    def handle_config_error(self, error: Exception) -> None
    def handle_auth_error(self, error: Exception) -> bool  # Returns retry flag
    def handle_extraction_error(self, error: Exception) -> None
    def handle_storage_error(self, error: Exception) -> None
    def send_notification(self, error_type: str, details: str) -> None
```

### Retry Logic

- **Cookie rotation**: Automatic retry with next available cookie
- **Network errors**: Exponential backoff with max 3 retries
- **Rate limiting**: Adaptive delay based on response headers
- **Critical failures**: Immediate abort with notification

## Testing Strategy

### Unit Testing

1. **Configuration Management Tests**
   - Configuration inheritance validation
   - Environment variable override testing
   - GitHub Actions environment detection

2. **Cookie Management Tests**
   - Cookie encryption/decryption
   - Rotation logic validation
   - Invalid cookie handling

3. **Data Extraction Tests**
   - Field filtering accuracy
   - Data validation logic
   - Error handling scenarios

### Integration Testing

1. **End-to-End Workflow Tests**
   - Complete crawling process simulation
   - Multi-format output validation
   - Database import verification

2. **GitHub Actions Tests**
   - Workflow execution validation
   - Artifact creation and storage
   - Secret management testing

### Performance Testing

1. **Load Testing**
   - Multiple creator data extraction
   - Large dataset processing
   - Memory usage optimization

2. **Reliability Testing**
   - Long-running workflow stability
   - Error recovery mechanisms
   - Resource cleanup validation

## Security Considerations

### Data Protection

1. **Cookie Security**
   - Encryption at rest in GitHub Secrets
   - Secure transmission and handling
   - Automatic cleanup after use

2. **Access Control**
   - GitHub repository access restrictions
   - Workflow execution permissions
   - Secret access limitations

### Compliance

1. **Rate Limiting**
   - Respectful crawling intervals
   - Platform terms of service compliance
   - Resource usage monitoring

2. **Data Privacy**
   - Public data only extraction
   - No personal information storage
   - Data retention policies

## Deployment and Operations

### GitHub Actions Setup

1. **Repository Configuration**
   - Branch protection rules
   - Required status checks
   - Workflow permissions

2. **Secret Management**
   - Cookie storage and rotation
   - Database connection strings
   - Notification webhooks

### Monitoring and Alerting

1. **Execution Monitoring**
   - Workflow success/failure tracking
   - Performance metrics collection
   - Resource usage monitoring

2. **Alert Configuration**
   - Critical error notifications
   - Cookie expiration warnings
   - Data quality alerts

### Maintenance

1. **Regular Updates**
   - Cookie refresh procedures
   - Configuration updates
   - Dependency management

2. **Data Management**
   - Artifact cleanup policies
   - Database maintenance
   - Log rotation