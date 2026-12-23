# Cloud Computing — Unit I Study Notes

**Course Code:** 315325 (Semester 5, K Scheme)

## 1. Definition & Essential Characteristics (NIST)
Cloud computing is a model for enabling ubiquitous, convenient, on-demand network access to a shared pool of configurable computing resources (networks, servers, storage, applications, and services) that can be rapidly provisioned and released with minimal management effort.

1. **On-Demand Self-Service:** Provision compute/storage automatically without human intervention.
2. **Broad Network Access:** Available over the network across laptops, tablets, and mobile phones.
3. **Resource Pooling:** Multi-tenant physical and virtual resources dynamically assigned by demand.
4. **Rapid Elasticity:** Capabilities scale outward and inward rapidly to match workload spikes.
5. **Measured Service:** Metering tracks usage (CPU hours, GB stored, bandwidth) for pay-as-you-go billing.

## 2. Cloud Deployment Models

| Deployment Model | Ownership / Access | Key Advantage | Key Limitation |
| :--- | :--- | :--- | :--- |
| **Public Cloud** | Third-party provider, shared multi-tenant | Low upfront cost, high elasticity | Shared hardware, strict compliance checks needed |
| **Private Cloud** | Dedicated to a single organization | Maximum control and data privacy | Higher capital and maintenance expenditure |
| **Community Cloud** | Shared by organizations with common goals | Shared compliance and split infrastructure cost | Limited scale compared to public cloud |
| **Hybrid Cloud** | Combination of public and private clouds | Keeps sensitive data private while bursting to public | Integration and networking complexity |

## 3. Cloud Service Models

| Service Model | Managed by Provider | Managed by User | Examples |
| :--- | :--- | :--- | :--- |
| **IaaS** | Hardware, Virtualization, Storage, Network | OS, Middleware, Runtime, Data, Applications | AWS EC2, OpenStack, Google Compute Engine |
| **PaaS** | Infrastructure, OS, Runtime, Middleware | Applications and Data | Google App Engine, Heroku, Azure App Service |
| **SaaS** | Entire stack from infrastructure to app | User configuration and content | Google Docs, Google Sheets, Microsoft 365 |
