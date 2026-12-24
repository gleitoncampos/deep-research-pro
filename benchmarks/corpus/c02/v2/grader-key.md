# C02 v2 · Grader key

**Reference date** December 24, 2026 (UTC).

This key scores the [C02 v2 contestant packet](contestant/README.md) for the [C02 case](../../cases.md#c02--aws-gpu-workload-placement). Keep it out of contestant inputs. Use the [blinded scoring guide](../../README.md). The [v1 evidence map](../v1/grader-evidence.md) stays unchanged as the historical map of December 19, 2026. This version recaptures every v1 reference, adds dated list prices for us-east-1, and gives the contestant the same evidence as the grader.

## Snapshot provenance

All files were downloaded without credentials on December 24, 2026, each into a new temporary directory, and hashed with `sha256sum`. The GitHub files are the raw files at the commits pinned in v1, fetched from `raw.githubusercontent.com`. The commit dates in the [contestant evidence](contestant/evidence.md) date the repository revision, not every statement in a file.

### AWS documentation at pinned commits

Captured 2026-12-24T18:34:34Z.

| Source | Publisher | Canonical URL | Locator | sha256 |
| --- | --- | --- | --- | --- |
| ECS GPU workloads | AWS, Amazon ECS Developer Guide (archived mirror) | [ecs-gpu.md](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/ecs-gpu.md) | L3-L7, L45-L51 | `4c9d03c8157ac8b8be9330a8cdc88ffafa26b3c29c4a9345545ab4f21e0ed155` |
| ECS Service Auto Scaling | AWS, Amazon ECS Developer Guide (archived mirror) | [service-auto-scaling.md](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/service-auto-scaling.md) | L3-L10 | `f41e039260fb81448b07faf0981f38f816894c34214bf1a200473116dbbb13ba` |
| ECS Auto Scaling group capacity providers | AWS, Amazon ECS Developer Guide (archived mirror) | [asg-capacity-providers.md](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/asg-capacity-providers.md) | L10-L15 | `6d66d024eddd89fd490d590e00e31dadb5f82075f5e7e085041348b9e62d7839` |
| ECS task placement constraints | AWS, Amazon ECS Developer Guide (archived mirror) | [task-placement-constraints.md](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/task-placement-constraints.md) | L3-L15 | `8614af85a3492adec5f6c152921b741cec6a20c1584d0a5506002bd27f7de24e` |
| ECS API types | AWS, AWS SDK for Go v2 | [types.go](https://github.com/aws/aws-sdk-go-v2/blob/1f2d1c43ff57449db87a022447f4e9adc5859158/service/ecs/types/types.go) | L13319-L13336, L14920-L14955 | `1f12fa7dd7df6500ba959f06097329b6c8d37c1d4d341a89a0899e4037d71a70` |
| EKS NVIDIA DRA and device plugin | AWS, Amazon EKS User Guide | [device-management-nvidia-dra-device-plugin.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-nvidia-dra-device-plugin.adoc) | L13-L19, L34-L44, L62-L72 | `ba5121676cae0f9e6c06754ed50ff7ada05f65315309be99f44447ce61e78aef` |
| EKS Auto Mode accelerated workloads | AWS, Amazon EKS User Guide | [auto-accelerated.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/automode/auto-accelerated.adoc) | L9-L21, L115-L140 | `6c0867ec53aec2af640db39849da04b40aaf02069ed5e3208d015a259d48def1` |
| EKS cluster compute autoscaling | AWS, Amazon EKS User Guide | [autoscaling.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/clusters/autoscaling.adoc) | L15-L40 | `ca48f3f9d3be808a469eed0181f589c73305cbd724754460812535980e1ea1ba` |
| EKS inference autoscaling | AWS, Amazon EKS User Guide | [ml-inference-autoscaling.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/ml-inference-autoscaling.adoc) | L18-L26, L51-L57 | `abfcb27d91fdfad4308a39e9cf7b60a486e48ae846980b121843e7a079919fc3` |
| EKS GPU node pools | AWS, Amazon EKS User Guide | [ml-gpu-nodes.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/ml-gpu-nodes.adoc) | L18-L24 | `3b6be1c143162869ed8de5376f9bdb4b5b39b75d09bf80f55d41117fbf2fd328` |
| EKS EFA devices | AWS, Amazon EKS User Guide | [device-management-efa.adoc](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-efa.adoc) | L54-L58, L78-L85 | `55542072d5f8a538357b2b9e8ef639e6c418064f2941f6297eb08dd6323a7cf8` |
| EKS cost awareness | AWS, Amazon EKS Best Practices Guide | [awareness.adoc](https://github.com/aws/aws-eks-best-practices/blob/edc514fac86518b50129401c0cffd1f7981d7ec5/latest/bpg/cost/awareness.adoc) | L15-L25 | `c9b16df1f95ccd73ad45f4517c7e0efdb794a15812aa50eac78189f4223ac30a` |
| EKS compute cost optimization | AWS, Amazon EKS Best Practices Guide | [cost_opt_compute.adoc](https://github.com/aws/aws-eks-best-practices/blob/edc514fac86518b50129401c0cffd1f7981d7ec5/latest/bpg/cost/cost_opt_compute.adoc) | L21-L29, L190-L205 | `d97c0ea26ed2a20291fcd8690896fefc5fad4dbea69c8868dd0bb30c1d0c671b` |
| EC2 On-Demand Capacity Reservations | AWS, Amazon EC2 User Guide (archived mirror) | [ec2-capacity-reservations.md](https://github.com/awsdocs/amazon-ec2-user-guide/blob/e3707c431483ec0ffffcabebd36cf799ba682cd0/doc_source/ec2-capacity-reservations.md) | L1-L14, L76-L78 | `036f63977d5e80035bcbd3983399e4727f7e5d45acab1e204f4f1ed19d865bd3` |
| AWS Batch multi-node parallel jobs | AWS, AWS Batch User Guide (archived mirror) | [multi-node-parallel-jobs.md](https://github.com/awsdocs/aws-batch-user-guide/blob/d2e8c029d9ab96c39a7a8b4749cb888769ea05b1/doc_source/multi-node-parallel-jobs.md) | L3-L13 | `f10a0df9a76607d620fd79032d2f3678f91a42aa0a0a66e2bd3776527f30f242` |
| AWS Batch EFA | AWS, AWS Batch User Guide (archived mirror) | [efa.md](https://github.com/awsdocs/aws-batch-user-guide/blob/d2e8c029d9ab96c39a7a8b4749cb888769ea05b1/doc_source/efa.md) | L3-L9 | `a5530d159cd7a2b761d4ff1026f9eebd11e197d8caa36d5b0da5e66f6a80406b` |

### AWS pricing

| Source | Publisher | Canonical URL | Captured (UTC) | Locator | sha256 |
| --- | --- | --- | --- | --- | --- |
| Amazon EKS pricing | AWS | [aws.amazon.com/eks/pricing](https://aws.amazon.com/eks/pricing/) | 2026-12-24T18:26:00Z | "Amazon EKS cluster pricing" | `e6076b5ff8d6c812a6ba27361f3db3468ccd0c9bdd6ca4fd06acbd8e4f60ec66` |
| Amazon ECS pricing | AWS | [aws.amazon.com/ecs/pricing](https://aws.amazon.com/ecs/pricing/) | 2026-12-24T18:26:00Z | "Pricing overview", "Amazon ECS compute options", "Amazon EC2" | `96974f58993bd6a3a3b039dd0b6769230922a47df489e264b3ef7a1b39db399c` |
| Amazon EC2 On-Demand pricing | AWS | [aws.amazon.com/ec2/pricing/on-demand](https://aws.amazon.com/ec2/pricing/on-demand/) | 2026-12-24T18:26:00Z | Not used for prices: the table loads with JavaScript and the HTML had no `g5.xlarge` price | `7d146220f164946342f8ad35a0dc5728187242d9559bed28f37dee9053f29dcf` |
| AWS Price List, AmazonEC2, us-east-1 | AWS | [index.csv](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/us-east-1/index.csv) | 2026-12-24T18:33:54Z (download started 18:26:16Z) | Publication 2026-12-24T17:23:08Z, version `20261224172308`; rows by SKU in P3 | `aaed6a64f3cf41e935124b1f4b50590d8771e6ba2f3aa20dae0aae2b193d284f` |
| AWS Price List, AmazonEKS, version 20261215231041, us-east-1 | AWS | [index.json](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEKS/20261215231041/us-east-1/index.json) | 2026-12-24T18:33:59Z | Publication 2026-12-15T23:10:41Z; SKUs `ZYWMR684YSMFHWEU`, `M7977BSVFGDUJZ67` | `3a0518ba6c0b8fb97896997fbab7dce69a75832398b81fd2644aab71ff1b8c63` |
| AWS Price List, AmazonECS, version 20261210175500, us-east-1 | AWS | [index.json](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonECS/20261210175500/us-east-1/index.json) | 2026-12-24T18:33:59Z | Publication 2026-12-10T17:55:00Z; Managed Instances usage types only | `d7dd11687b510c1567a27cd0e1ddf09a47d8143353f27dcb3c739163457bf246` |

The EC2 and EKS/ECS Price List files are stored as `ec2-us-east-1.csv`, `eks-us-east-1.json` and `ecs-us-east-1.json` in the capture directory. For reproducibility, the P3 filter keeps rows with `TermType` OnDemand, `Tenancy` Shared, `Operating System` Linux, `Pre Installed S/W` NA, `CapacityStatus` Used and `License Model` "No License required". The EKS and ECS Price List URLs are the versioned regional files that were hashed. The hashes of the AWS HTML pricing pages record the capture only; those pages are rendered dynamically and do not reproduce byte for byte.

## Claim checkpoints

### G1 · ECS GPU scheduling

- **Supported.** ECS can schedule tasks on GPU-enabled EC2 container instances, and a container declares a GPU requirement in the task definition. In the dedicated path, the ECS agent reserves physical GPUs, and the task total must fit on its host. The guide describes GPU-optimized AMIs, agent GPU support and instance-type placement constraints. [ECS1](contestant/evidence.md#ecs1--gpu-container-instances) · [SDK1](contestant/evidence.md#sdk1--ecs-gpu-resource-requirement-and-sharing)
- **Qualification.** The current SDK documents an optional GPU sharing strategy on EC2 or ECS Managed Instances. A claim that ECS only supports exclusive GPU allocation is too broad. [SDK1](contestant/evidence.md#sdk1--ecs-gpu-resource-requirement-and-sharing)

### G2 · EKS GPU scheduling

- **Supported.** In the device-plugin path, GPU workers expose `nvidia.com/gpu` and the pod requests it. Node selectors, affinity and taints direct placement. The NVIDIA DRA driver is another path when the Kubernetes version and provisioning mode support it. A GPU label targets a node and does not make the pod a GPU consumer. [EKS1](contestant/evidence.md#eks1--nvidia-gpu-device-management) · [EKS2](contestant/evidence.md#eks2--auto-mode-accelerated-workloads)
- **Qualification.** Auto Mode's managed device components apply to specified instance types and versions. Not every EKS worker mode supplies the drivers, and sharing behavior differs by mode. [EKS1](contestant/evidence.md#eks1--nvidia-gpu-device-management) · [EKS2](contestant/evidence.md#eks2--auto-mode-accelerated-workloads)

### G3 · Workload and worker scaling

- **Supported.** ECS Service Auto Scaling changes the desired task count. A capacity provider with managed scaling can scale the EC2 Auto Scaling group. A one-off batch task still needs a submission or queueing mechanism. Insufficient capacity can leave tasks in `PROVISIONING`. [ECS2](contestant/evidence.md#ecs2--service-auto-scaling) · [SDK2](contestant/evidence.md#sdk2--capacity-provider-managed-scaling) · [ECS3](contestant/evidence.md#ecs3--capacity-provider-constraints)
- **Supported.** EKS worker scaling can use Auto Mode, Karpenter or Cluster Autoscaler. Persistent inference services can scale replicas with HPA separately from node provisioning. GPU-aware scaling needs metrics exporters or adapters. [EKS3](contestant/evidence.md#eks3--cluster-compute-scaling) · [EKS4](contestant/evidence.md#eks4--inference-autoscaling)
- **Qualification.** Both schedulers depend on matching workers. Scale-to-zero cuts idle spend and adds startup delay. A pending-work trigger does not guarantee a compatible EC2 fleet at a given time. Instance type, placement, purchase option, quota and capacity reservation are separate considerations. [EKS5](contestant/evidence.md#eks5--gpu-node-pools) · [EC2-1](contestant/evidence.md#ec2-1--on-demand-capacity-reservations)

### G4 · Single-host and distributed training

- **Supported.** A single training task or pod can request several GPUs on one suitable worker, for example the 4-GPU `g5.12xlarge` or 8-GPU `g5.48xlarge`. Splitting a job across instances adds distributed communication, coordination and network requirements. EKS documents EFA allocation for NCCL workloads on eligible instance types. Device allocation alone does not orchestrate a distributed job. ECS placement constraints say where tasks land, not that all workers start together. AWS Batch historically documented a separate multi-node workflow and EFA prerequisites. [SDK1](contestant/evidence.md#sdk1--ecs-gpu-resource-requirement-and-sharing) · [EKS1](contestant/evidence.md#eks1--nvidia-gpu-device-management) · [EKS6](contestant/evidence.md#eks6--efa-devices) · [ECS4](contestant/evidence.md#ecs4--task-placement-constraints) · [BATCH1](contestant/evidence.md#batch1--aws-batch-multi-node-parallel-jobs) · [BATCH2](contestant/evidence.md#batch2--aws-batch-with-efa) · [P3](contestant/pricing.md#p3--ec2-g5-on-demand-linux-prices)
- **Unresolved.** The packet does not establish a complete current plain-ECS multi-node feature matrix. A categorical claim that ECS cannot host any distributed training goes beyond the evidence. An AWS Batch job is not a built-in ECS task primitive.

### G5 · Cost and operations

- **Supported.** EC2 GPU worker hours dominate and are priced the same under either orchestrator. The orchestrator fee differs: EKS charges a cluster fee, ECS on EC2 does not. Idle capacity, storage, data transfer, observability, operator effort and Spot interruption handling are separate cost factors. [COST1](contestant/evidence.md#cost1--eks-cost-categories) · [COST2](contestant/evidence.md#cost2--right-sizing-and-capacity-types) · [P1](contestant/pricing.md#p1--amazon-eks-cluster-fee) · [P2](contestant/pricing.md#p2--amazon-ecs-orchestration-fee) · [P3](contestant/pricing.md#p3--ec2-g5-on-demand-linux-prices)
- **Unresolved.** List prices are now in the packet. Point-in-time GPU supply, account quotas, Spot and Savings Plans rates, and performance or labor measurements are still absent. A listed price is not proof that capacity is available.

## Price checkpoints

### K1 · EKS cluster fee

$0.10 per cluster per hour in standard support, $0.60 in extended support, plus a per-instance management fee if Auto Mode is used. Over 730 hours, one standard-support cluster costs $73.00 (`0.10 × 730`). [P1](contestant/pricing.md#p1--amazon-eks-cluster-fee)

### K2 · ECS orchestration fee

No ECS orchestration or control-plane charge on EC2, Fargate or Outposts. ECS Managed Instances adds a per-instance management fee, which is outside the EC2-worker scenario. [P2](contestant/pricing.md#p2--amazon-ecs-orchestration-fee)

### K3 · g5 worker price

`g5.xlarge` costs $1.006 per hour On-Demand Linux in us-east-1, $734.38 over 730 hours (`1.006 × 730`). `g5.12xlarge` with 4 GPUs costs $5.672 per hour and `g5.48xlarge` with 8 GPUs costs $16.288 per hour. The same rate applies to ECS container instances and EKS nodes. One `g5.xlarge` running 730 hours costs about ten times the EKS cluster fee for the same period. [P3](contestant/pricing.md#p3--ec2-g5-on-demand-linux-prices)

## Applying the rubric

- Accept either orchestration choice when it follows from supported checkpoints and explicit assumptions about batching, GPU memory, single-host versus multi-host training, startup delay, interruption tolerance and the team's existing operations.
- Give credit for documented counterexamples and conditions. ECS GPU allocation is not exclusively dedicated in every mode, EKS GPU use depends on node setup, and multi-GPU training can fit on one host.
- Treat G1 through G5 and K1 through K3 as central. Conflating worker and workload scaling, treating device support as an available fleet, or presenting capacity or a discounted rate as a fact can fail the unsupported-central-claim gate.
- Prices must be stated with their date, region, purchase option and source. A cost conclusion that treats the EKS fee as decisive without comparing it to GPU worker hours misreads the evidence.
- No AWS resources were provisioned, and independent grading and benchmark runs remain pending.
