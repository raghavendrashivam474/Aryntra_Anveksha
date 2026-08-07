\# Backend



The backend directory contains the reusable engineering foundation for Aryntra-based applications.



The goal of this backend is to provide generic infrastructure that can be reused across multiple domains without introducing business-specific logic.



\---



\## Structure



```text

backend/

│

├── api/

├── core/

├── database/

├── decision\_engine/

├── testing/

└── utils/

```



\---



\## Responsibilities



\### api/



HTTP interface layer.



Responsibilities:



\- Route registration

\- Request validation

\- Response formatting

\- Health endpoints



Business logic should never live here.



\---



\### core/



Framework-wide infrastructure.



Contains:



\- Configuration

\- Logging

\- Constants

\- Exceptions



\---



\### database/



Persistence infrastructure.



Contains:



\- Database connection

\- Database abstractions

\- Migration templates



No product-specific schema belongs here.



\---



\### decision\_engine/



Hybrid decision framework.



Responsibilities:



\- Rule execution

\- AI orchestration

\- Hybrid routing



Business rules are implemented by consuming projects.



\---



\### testing/



Reusable testing infrastructure.



Shared testing utilities belong here.



\---



\### utils/



Generic helper utilities.



Examples:



\- Validators

\- Parsers

\- Formatters

\- Converters



Business helpers do not belong here.



\---



\## Design Principles



\- Domain agnostic

\- Clean Architecture

\- Extensible

\- Modular

\- Infrastructure before business logic

