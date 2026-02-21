# Research Bibliography

Complete bibliography of research papers referenced in VoiceForge implementation.

## Attention & Transformers

1. **Vaswani et al. (2017)**. "Attention Is All You Need". *Advances in Neural Information Processing Systems (NeurIPS)*, 30.
   - Foundation of transformer architecture
   - Introduces self-attention mechanism
   - Complexity: O(n²) per layer

2. **Devlin et al. (2018)**. "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding". *Proceedings of NAACL-HLT*, 4171-4186.
   - Bidirectional encoder representations
   - Masked language modeling
   - 110M-340M parameters

3. **Rogers et al. (2020)**. "A Primer in BERTology: What we know about how BERT works". *arXiv:2002.12327*.
   - Comprehensive BERT analysis
   - Attention pattern studies
   - Linguistic knowledge capture

4. **Elhage et al. (2021)**. "A Mathematical Framework for Transformer Circuits". *Anthropic*.
   - Mechanistic interpretability framework
   - Attention head categorization
   - Circuit tracing methods

## Uncertainty Quantification

5. **Blundell et al. (2015)**. "Weight Uncertainty in Neural Networks". *International Conference on Machine Learning (ICML)*, 1613-1622.
   - Bayesian neural networks via variational inference
   - Bayes by Backprop algorithm
   - Uncertainty estimation in weights

6. **Gal & Ghahramani (2016)**. "Dropout as a Bayesian Approximation: Representing Model Uncertainty in Deep Learning". *ICML*, 1050-1059.
   - MC Dropout for uncertainty
   - Bayesian interpretation of dropout
   - Epistemic uncertainty estimation

7. **Lakshminarayanan et al. (2017)**. "Simple and Scalable Predictive Uncertainty Estimation using Deep Ensembles". *NeurIPS*, 30.
   - Deep ensembles for uncertainty
   - Adversarial training
   - NLL vs ensemble diversity

## Event Sourcing & CQRS

8. **Fowler (2005)**. "Event Sourcing". *martinfowler.com*.
   - Pattern definition and motivation
   - Temporal query support
   - Complete audit trail

9. **Vernon (2013)**. "Implementing Domain-Driven Design". *Addison-Wesley Professional*.
   - Aggregate boundaries
   - Event sourcing implementation
   - CQRS architecture

10. **Newman (2021)**. "Building Microservices: Designing Fine-Grained Systems" (2nd Edition). *O'Reilly Media*.
    - Event-driven architecture
    - Saga pattern implementation
    - Distributed transaction coordination

## Chaos Engineering

11. **Basiri et al. (2016)**. "Chaos Engineering". *IEEE Software*, 33(3), 35-41.
    - Principles of chaos engineering
    - Steady-state hypothesis
    - Production experimentation

12. **Nygard (2018)**. "Release It! Design and Deploy Production-Ready Software" (2nd Edition). *Pragmatic Bookshelf*.
    - Circuit breaker pattern
    - Bulkhead pattern
    - Timeout and retry strategies

## Streaming Algorithms

13. **Cormode & Muthukrishnan (2005)**. "An Improved Data Stream Summary: The Count-Min Sketch and its Applications". *Journal of Algorithms*, 55(1), 58-75.
    - Count-Min Sketch data structure
    - O(1) update and query
    - ε-approximation guarantees

14. **Flajolet et al. (2007)**. "HyperLogLog: The Analysis of a Near-Optimal Cardinality Estimation Algorithm". *Discrete Mathematics & Theoretical Computer Science*, AH, 127-146.
    - Cardinality estimation
    - O(log log n) space complexity
    - 1.04/√m standard error

15. **Vitter (1985)**. "Random Sampling with a Reservoir". *ACM Transactions on Mathematical Software*, 11(1), 37-57.
    - Reservoir sampling algorithm
    - O(1) space complexity
    - Uniform sampling from streams

16. **Dunning (2013)**. "The t-digest: Efficient Estimates of Distributions". *Software Impacts*, 7, 100049.
    - Accurate quantile estimation
    - High accuracy at tails
    - O(log n) space complexity

## Neural Architecture Search

17. **Liu et al. (2018)**. "DARTS: Differentiable Architecture Search". *International Conference on Learning Representations (ICLR)*.
    - Differentiable NAS
    - Bi-level optimization
    - Continuous relaxation

## Graph Neural Networks

18. **Veličković et al. (2017)**. "Graph Attention Networks". *ICLR*.
    - Attention mechanisms on graphs
    - Spectral graph convolutions
    - Multi-head attention

## Formal Verification

19. **Pierce (2002)**. "Types and Programming Languages". *MIT Press*.
    - Type systems theory
    - Operational semantics
    - Safety guarantees

## Additional References

### Web Technologies

- **WebGPU Specification**. W3C GPU for the Web Community Group.
- **WebNN API**. W3C Machine Learning for the Web Community Group.
- **Speculation Rules API**. WICG (Web Incubator Community Group).
- **View Transitions API**. CSS Working Group Draft.

### Performance Engineering

- **Lighthouse Performance Scoring**. Google Chrome Team.
- **Web Vitals**. Google Chrome Team.
  - Largest Contentful Paint (LCP)
  - Interaction to Next Paint (INP)
  - Cumulative Layout Shift (CLS)

---

**Document Version**: 1.0  
**Last Updated**: February 2026  
**Total Papers**: 19
