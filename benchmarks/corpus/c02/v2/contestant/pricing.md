# AWS list prices · US East (N. Virginia)

These are paraphrased excerpts and extracted rows from official AWS pricing sources, captured on December 24, 2026 between 18:26 and 18:34 UTC. Prices are in USD, before tax, credits, Savings Plans, Reserved Instances or Spot discounts. They are list prices only. They say nothing about available capacity, account quotas or performance.

## P1 · Amazon EKS cluster fee

The Amazon EKS pricing page, section "Amazon EKS cluster pricing", states the following:

- Each EKS cluster costs $0.10 per hour while its Kubernetes version is in standard support.
- A cluster on a version in extended support costs $0.60 per hour.
- Optional Provisioned Control Plane tiers cost more, from $1.65 to $13.90 per cluster per hour.
- EKS Auto Mode adds a management fee that varies by EC2 instance type, on top of the EC2 instance price.
- Worker resources are billed separately, such as EC2 instances, EBS volumes, public IPv4 addresses and cross-AZ traffic from nodes to the control plane.

The AWS Price List API file for Amazon EKS, published December 15, 2026, corroborates the base fee. SKU `ZYWMR684YSMFHWEU`, usage type `USE1-AmazonEKS-Hours:perCluster`, "Amazon EKS cluster usage in US East (N. Virginia)", is $0.10 per hour, effective December 1, 2026. SKU `M7977BSVFGDUJZ67` is the extended support add-on at $0.50 per hour, which matches the $0.60 total.

Source: [Amazon EKS pricing](https://aws.amazon.com/eks/pricing/) · [AWS Price List, AmazonEKS, version 20261215231041, us-east-1](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEKS/20261215231041/us-east-1/index.json)

## P2 · Amazon ECS orchestration fee

The Amazon ECS pricing page, sections "Pricing overview", "Amazon ECS compute options" and "Amazon EC2", states the following:

- There is no additional charge for Amazon ECS orchestration. The user pays for the AWS resources that run the containers.
- With EC2 compute, the user pays for resources such as EC2 instances, EBS volumes and public IPv4 addresses, with no ECS management fee. The same applies to Fargate and Outposts, which have their own compute rates.
- ECS Managed Instances is a separate option that adds a per-instance management fee on top of the EC2 price.

The AWS Price List API file for Amazon ECS, published December 10, 2026, lists management-hour usage types for ECS Managed Instances. It has no per-cluster or control-plane usage type.

Source: [Amazon ECS pricing](https://aws.amazon.com/ecs/pricing/) · [AWS Price List, AmazonECS, version 20261210175500, us-east-1](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonECS/20261210175500/us-east-1/index.json)

## P3 · EC2 g5 On-Demand Linux prices

The EC2 On-Demand pricing page loads its price table with JavaScript, and the captured HTML contained no instance prices. These rows come from the AWS Price List API file for Amazon EC2 in us-east-1, publication date December 24, 2026 17:23 UTC, version `20261224172308`. Filter: On-Demand, shared tenancy, Linux, no pre-installed software, no license required, capacity status "Used", usage type `BoxUsage:<instance>`. All prices are effective December 1, 2026. The Price List gives a GPU count and GPU memory per instance, not the GPU model.

| Instance | vCPU | Memory | GPUs | Total GPU memory | USD per hour | SKU |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `g5.xlarge` | 4 | 16 GiB | 1 | 24 GB | 1.006 | `79BRGEEZC6TARVWJ` |
| `g5.2xlarge` | 8 | 32 GiB | 1 | 24 GB | 1.212 | `FX9TUYTJKEENVBSR` |
| `g5.4xlarge` | 16 | 64 GiB | 1 | 24 GB | 1.624 | `4GQWNPC9K2PZAY97` |
| `g5.8xlarge` | 32 | 128 GiB | 1 | 24 GB | 2.448 | `ZYF8F3CMDWWA922R` |
| `g5.16xlarge` | 64 | 256 GiB | 1 | 24 GB | 4.096 | `78FWGYT4JDPYRX37` |
| `g5.12xlarge` | 48 | 192 GiB | 4 | 96 GB | 5.672 | `UH59G55UJ94HZTJJ` |
| `g5.24xlarge` | 96 | 384 GiB | 4 | 96 GB | 8.144 | `XMHS39S3F8364NM9` |
| `g5.48xlarge` | 192 | 768 GiB | 8 | 192 GB | 16.288 | `YX5WAG89Y55938RB` |

The same worker price applies whether the instance runs as an ECS container instance or an EKS node. Spot, Savings Plans and Capacity Reservation rates are not part of this packet.

Source: [AWS Price List, AmazonEC2, us-east-1, current](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/current/us-east-1/index.csv)
