# AWS documentation excerpts

These are paraphrased excerpts from official AWS-owned GitHub repositories. Each link points to a file at a fixed commit, with the line range that supports the excerpt. The files were retrieved on December 24, 2026 at 18:34 UTC. The commit dates differ by source, as listed below. They date the repository revision, not every statement in a file.

| Prefix | Source | Revision date | Scope note |
| --- | --- | --- | --- |
| ECS | Amazon ECS Developer Guide, archived AWS mirror | June 15, 2023 | Placement and scaling mechanics. Instance lists and restrictions are dated. |
| SDK | AWS SDK for Go v2, generated ECS API types | December 18, 2026 | Current API documentation for ECS resource and scaling fields. |
| EKS | Amazon EKS User Guide | November 26, 2026 | Configuration-specific GPU, scaling and EFA guidance. Check the stated Kubernetes version and node provisioning mode. |
| COST | Amazon EKS Best Practices Guide | November 4, 2026 | Cost and right-sizing guidance without regional prices. |
| EC2 | Amazon EC2 User Guide, archived AWS mirror | June 15, 2023 | On-Demand Capacity Reservations. |
| BATCH | AWS Batch User Guide, archived AWS mirror | April 9, 2022 | A separate managed batch service. Instance lists are dated. |

## ECS1 · GPU container instances

ECS runs GPU workloads on clusters whose EC2 container instances have GPUs. AWS provides a GPU-optimized AMI with NVIDIA drivers and a GPU-enabled container runtime. A task definition can declare a number of GPUs per container, and ECS places the task on a GPU instance and pins physical GPUs to the container. The guide's table of supported GPU instances runs through the p2, p3, p4d, g3, g4dn and g5 families, including `g5.xlarge` with 1 GPU and `g5.12xlarge` with 4 GPUs. Clusters can mix GPU and non-GPU instances. The agent setting `ECS_ENABLE_GPU_SUPPORT` must be `true`. Placement constraints on instance type attributes can steer tasks to particular instances.

[ECS GPU overview](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/ecs-gpu.md#L3-L7) · [ECS GPU considerations](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/ecs-gpu.md#L45-L51)

## SDK1 · ECS GPU resource requirement and sharing

The current ECS `ResourceRequirement` type assigns GPUs, Neuron devices or Elastic Inference accelerators to a container. For a GPU, the value is the number of physical GPUs the ECS agent reserves for the container. The total reserved for all containers in a task cannot exceed the GPUs available on its container instance, and `ALL` allocates every GPU on the instance. An optional sharing strategy lets a container share a GPU with other containers. Without one, the container has exclusive use of each assigned GPU. GPU sharing works for tasks on EC2 instances or ECS Managed Instances, but not for task definitions that require `EXTERNAL` compatibility.

[SDK GPU reservation](https://github.com/aws/aws-sdk-go-v2/blob/1f2d1c43ff57449db87a022447f4e9adc5859158/service/ecs/types/types.go#L14920-L14955) · [SDK sharing strategy](https://github.com/aws/aws-sdk-go-v2/blob/1f2d1c43ff57449db87a022447f4e9adc5859158/service/ecs/types/types.go#L14934-L14944) · [SDK GPU count per task](https://github.com/aws/aws-sdk-go-v2/blob/1f2d1c43ff57449db87a022447f4e9adc5859158/service/ecs/types/types.go#L14946-L14955)

## ECS2 · Service Auto Scaling

ECS Service Auto Scaling changes the desired number of tasks in an ECS service through Application Auto Scaling. It can use target tracking, step scaling or scheduled scaling, driven by CloudWatch metrics such as the service's average CPU and memory use.

[ECS task count](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/service-auto-scaling.md#L3-L10)

## SDK2 · Capacity provider managed scaling

When managed scaling is on for an Auto Scaling group capacity provider, ECS manages the group's scale-out and scale-in with a target tracking policy on an ECS-managed metric. When it is off, the user must scale the group.

[SDK managed scaling](https://github.com/aws/aws-sdk-go-v2/blob/1f2d1c43ff57449db87a022447f4e9adc5859158/service/ecs/types/types.go#L13319-L13336)

## ECS3 · Capacity provider constraints

An Auto Scaling group used as a capacity provider needs a maximum size above zero to scale out. If the group cannot scale out enough for the tasks being run, those tasks do not move past the `PROVISIONING` state. Managed termination protection requires managed scaling.

[ECS capacity constraints](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/asg-capacity-providers.md#L10-L15)

## ECS4 · Task placement constraints

A placement constraint is a rule evaluated during task placement. At least one container instance must match it, or the task stays `PENDING`. The `distinctInstance` type places each task on a different instance, and `memberOf` places tasks on instances that satisfy a cluster query expression.

[ECS placement constraints](https://github.com/awsdocs/amazon-ecs-developer-guide/blob/49232cf2ab3bbe78781a45fb1a4c4cf7eee8790a/doc_source/task-placement-constraints.md#L3-L15)

## EKS1 · NVIDIA GPU device management

EKS supports two mechanisms for NVIDIA GPUs: the NVIDIA DRA driver and the NVIDIA Kubernetes device plugin. AWS recommends the DRA driver for new deployments on Kubernetes 1.34 and later. It is supported on EKS Auto Mode, Karpenter, managed node groups and self-managed nodes, and the device plugin remains supported on all of them for all Kubernetes versions. Auto Mode includes the DRA driver in the node runtime from Kubernetes 1.36. For GPU sharing such as MIG or time-slicing, AWS recommends static DRA configuration or the device plugin, and some dynamic sharing features are alpha and unavailable in Auto Mode. The device plugin advertises an integer count of the `nvidia.com/gpu` extended resource. NVIDIA node labels are informational and used for node targeting. To run on a GPU, the pod must request a GPU resource such as `nvidia.com/gpu`, and labels in a node selector or affinity constrain which GPU nodes it lands on.

[EKS resource mechanisms and versions](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-nvidia-dra-device-plugin.adoc#L13-L19) · [EKS device plugin resource requests](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-nvidia-dra-device-plugin.adoc#L34-L44) · [EKS resource requests and node targeting](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-nvidia-dra-device-plugin.adoc#L62-L72)

## EKS2 · Auto Mode accelerated workloads

EKS Auto Mode includes drivers and device plugins for certain instance types, including NVIDIA GPUs, AWS Trainium and Inferentia, plus the components that manage EFA network devices. The user does not install or update them. The tutorial's example pod selects Auto Mode nodes with a specific GPU name, requests one `nvidia.com/gpu`, and tolerates the GPU taint that the node pool sets.

[EKS Auto Mode components](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/automode/auto-accelerated.adoc#L9-L21) · [EKS Auto Mode node pool example](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/automode/auto-accelerated.adoc#L115-L140)

## EKS3 · Cluster compute scaling

EKS Auto Mode creates a node when a pod cannot fit on existing nodes, and consolidates and deletes nodes. It builds on Karpenter. EKS also supports self-managed Karpenter, which the customer installs and operates, and the Kubernetes Cluster Autoscaler, which uses Auto Scaling groups.

[EKS compute scaling](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/clusters/autoscaling.adoc#L15-L40)

## EKS4 · Inference autoscaling

The guide describes autoscaling GPU inference in two stages. In node scaling, pods that do not fit stay `Pending` and Karpenter provisions GPU nodes, then removes them when replicas scale down. In pod scaling, the Horizontal Pod Autoscaler adds replicas when a metric crosses a threshold. Kubernetes supplies CPU and memory metrics to the autoscaler by default but not GPU or inference metrics. GPU-based scaling needs exporters, such as the DCGM exporter, and adapters that expose those metrics.

[EKS inference scaling layers](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/ml-inference-autoscaling.adoc#L18-L26) · [EKS metrics dependencies](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/ml-inference-autoscaling.adoc#L51-L57)

## EKS5 · GPU node pools

The guide defines Auto Mode or Karpenter node pools that create EC2 GPU nodes as GPU workloads are scheduled and remove them when no longer needed. It recommends separate node pools by workload type. For inference it favors smaller G-family instances with Spot capacity and scale-to-zero behavior.

[EKS GPU worker configuration](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/ml-gpu-nodes.adoc#L18-L24)

## EKS6 · EFA devices

AWS recommends EFA DRA drivers for new deployments on Kubernetes 1.34 and later. Auto Mode includes the EFA DRA driver from Kubernetes 1.36, while Karpenter, managed node groups and self-managed nodes need it installed. With EFA, machine learning applications that use NCCL can scale to thousands of GPUs. EFA is supported on a specific set of EC2 instance types. AWS recommends an EFA-enabled type that also has accelerators, advises comparing the number of EFA network cards with accelerators, vCPUs and memory, and shows how to check which types and Availability Zones offer EFA in a Region.

[EKS EFA onboarding and NCCL](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-efa.adoc#L54-L58) · [EKS EFA instance and zone considerations](https://github.com/awsdocs/amazon-eks-user-guide/blob/cecf8f2805a6cbf98b1042943260379e282b49e9/latest/ug/ml/device-management-efa.adoc#L78-L85)

## COST1 · EKS cost categories

The guide shows how to filter AWS Cost Explorer for EKS control plane costs and for Fargate pod costs as separate categories.

[COST control plane category](https://github.com/aws/aws-eks-best-practices/blob/edc514fac86518b50129401c0cffd1f7981d7ec5/latest/bpg/cost/awareness.adoc#L15-L25)

## COST2 · Right-sizing and capacity types

In most EKS clusters, the EC2 instances that run the workloads are the bulk of the cost. Container requests should match actual use, because inflated requests leave unused capacity. The guide recommends HPA for replicas, VPA for requests and a node autoscaler for node count. It lists Spot, Savings Plans, On-Demand and Fargate as capacity types with different trade-offs. Spot offers discounts of up to 90% but can be interrupted or unavailable, so workloads need interruption handling and a variety of instance types.

[COST resource sizing](https://github.com/aws/aws-eks-best-practices/blob/edc514fac86518b50129401c0cffd1f7981d7ec5/latest/bpg/cost/cost_opt_compute.adoc#L21-L29) · [COST purchase options and interruption](https://github.com/aws/aws-eks-best-practices/blob/edc514fac86518b50129401c0cffd1f7981d7ec5/latest/bpg/cost/cost_opt_compute.adoc#L190-L205)

## EC2-1 · On-Demand Capacity Reservations

On-Demand Capacity Reservations reserve capacity for EC2 instances in a specific Availability Zone for any duration, to reduce the risk of not getting On-Demand capacity under constraints. Billing starts when the reservation is provisioned. The number of instances that can be reserved is limited by the account's On-Demand instance quota minus the instances already running.

[EC2 reservation scope](https://github.com/awsdocs/amazon-ec2-user-guide/blob/e3707c431483ec0ffffcabebd36cf799ba682cd0/doc_source/ec2-capacity-reservations.md#L1-L14) · [EC2 quota dependency](https://github.com/awsdocs/amazon-ec2-user-guide/blob/e3707c431483ec0ffffcabebd36cf799ba682cd0/doc_source/ec2-capacity-reservations.md#L76-L78)

## BATCH1 · AWS Batch multi-node parallel jobs

AWS Batch multi-node parallel jobs run a single job across multiple EC2 instances, including distributed GPU model training. The job definition sets the number of nodes. A main node starts first, then the child nodes. The job status follows the main node, and retries are triggered by main-node failure only. Each node runs one job container. The application must contain its own distributed communication frameworks and libraries.

[AWS Batch multi-node job model](https://github.com/awsdocs/aws-batch-user-guide/blob/d2e8c029d9ab96c39a7a8b4749cb888769ea05b1/doc_source/multi-node-parallel-jobs.md#L3-L13)

## BATCH2 · AWS Batch with EFA

At this 2022 revision, AWS Batch supported EFA only under listed conditions: a compute environment of specific instance types, an AMI with a supporting OS and the EFA driver loaded, a self-referencing security group, a shared cluster placement group, and a job definition that passes the EFA device through to the container.

[AWS Batch EFA conditions](https://github.com/awsdocs/aws-batch-user-guide/blob/d2e8c029d9ab96c39a7a8b4749cb888769ea05b1/doc_source/efa.md#L3-L9)
