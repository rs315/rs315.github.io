# Week 1 Homework — GPU Media Worker

**Course:** Production AI Agents for Generative Media · DataTalks.Club

## Creative idea

I wanted to create a visual representation of a variable in Python. I chose this topic to make an abstract programming concept easier for beginners to grasp through an illustration.

## Generation setup

| Item | Result |
| --- | --- |
| Model | Z-Image-Turbo |
| Modality | Image |
| Execution | Nebius Serverless AI Endpoint |
| GPU | NVIDIA B300 |
| Output | 10 images at 1024 × 1024 pixels |

## Generation time

The median end-to-end request time was **1.42 seconds per image** across all 10 requests, measured from the Python client. The first request took **3.06 seconds**. The next nine averaged **1.41 seconds**.

## Projected cost at 1,000 images

At **$0.22 per minute**, the measured average on a warm endpoint gives an estimated cost of **$0.00517 per image**, or **$5.17 for 1,000 images**.

With one observed cold start of approximately **8 minutes 21 seconds**, the estimate is **$0.00701 per image**, or **$7.01 for 1,000 images**. The projection assumes sequential requests and excludes idle time and taxes.
