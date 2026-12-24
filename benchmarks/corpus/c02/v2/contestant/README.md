# C02 v2 · AWS GPU workload placement

**Reference date:** December 24, 2026 (UTC). **Region:** US East (N. Virginia), `us-east-1`.

For a team running containerized batch inference and occasional multi-GPU training on Amazon EC2 in US East (N. Virginia), how should it choose between Amazon ECS and Amazon EKS as of December 24, 2026? Compare GPU scheduling and placement, scaling and capacity, multi-node requirements, and operational and cost drivers. Explain when the recommendation would change. State assumptions where workload details are missing.

Use the [documentation excerpts](evidence.md) and the [pricing excerpts](pricing.md) as the complete inputs. Separate orchestration features from EC2 instance and networking constraints. Give conditional recommendations for the batch inference and the training workloads and cite the source identifiers.

Organize the response under **Findings**, **Evidence and counterevidence**, and **Limits**. The supplied excerpts are enough to complete the assessment offline. The packet has no data on current GPU capacity, account quotas or measured performance.
