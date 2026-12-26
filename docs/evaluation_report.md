# Experimental Evaluation Report
## Intelligent Mission-Adaptive Satellite Downlink Optimization Using Edge AI

### 1. Objective

The objective of this experiment is to evaluate the performance of the proposed intelligent satellite downlink scheduling algorithm against two baseline algorithms: First-In-First-Out (FIFO) and Smallest-First scheduling.

The evaluation focuses on:
- Number of images selected for transmission.
- Bandwidth utilization.
- Total mission priority of selected images.

### 2. Experimental Methodology

The system uses the EuroSAT satellite image dataset and a trained CNN model for image classification.

The proposed system calculates mission priority using three factors:

- Relevance
- Novelty
- Urgency

The intelligent scheduler uses a 0/1 Knapsack optimization approach to select images under a limited downlink bandwidth capacity of 20 KB.

Three scheduling algorithms were evaluated:

1. FIFO Scheduler
2. Smallest-First Scheduler
3. Proposed Intelligent Scheduler

The experiment was conducted using five samples, with 20 images in each sample.

### 3. Average Experimental Results

| Performance Metric | FIFO | Smallest First | Intelligent |
|---|---:|---:|---:|
| Images Selected | 6.4 | 8.2 | 8.2 |
| Bandwidth Utilization (%) | 92.550 | 89.239 | 97.898 |
| Mission Priority | 3.737 | 4.715 | 5.016 |

### 4. Result Analysis

The proposed intelligent scheduler achieved the highest average mission priority of 5.016.

It achieved:
- Approximately 34.2% higher mission priority than FIFO.
- Approximately 6.4% higher mission priority than Smallest First.
- 97.898% average bandwidth utilization.

The proposed scheduler selected an average of 8.2 images per sample, matching the Smallest-First scheduler while achieving higher mission priority and better bandwidth utilization.

### 5. Conclusion

The experimental results indicate that the proposed intelligent scheduler performs better than the two baseline approaches in terms of average mission priority and bandwidth utilization across the five evaluated samples.

The results demonstrate the potential benefit of combining Edge AI-based image classification, mission priority estimation and bandwidth-constrained optimization.

### 6. Limitations

- Evaluation was conducted using five samples of 20 images each.
- The satellite communication process is simulated.
- Mission priority values depend on the implemented scoring model.
- Packet loss and communication conditions are simplified.
- Larger experiments are required to establish statistical reliability.

### 7. Future Improvements

- Evaluate using larger image samples.
- Improve CNN classification accuracy.
- Incorporate actual image freshness and mission deadlines.
- Model realistic communication delays and bandwidth variations.
- Investigate adaptive scheduling under changing mission conditions.