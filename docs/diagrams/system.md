# System
```mermaid
flowchart LR
  CSV --> V[Validate row] --> H[Hash table: member to rounds]
  V --> X[Rejected, with reason]
  H --> C{All paid?} --> Q[Linked queue] --> B[Beneficiary]
```
# Structures
```mermaid
flowchart LR
  subgraph HashTable
    b0[bucket 0] --> e1["M004, rounds"]
    b1[bucket 1] --> e2["M001, rounds"] --> e3["M012, rounds"]
  end
  subgraph LinkedQueue
    head --> n1[M004] --> n2[M005] --> n3[M006] --> tail
  end
```
(Bucket positions are illustrative.)
