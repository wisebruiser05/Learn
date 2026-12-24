# AI book (agents)

## Part 10: AI ki duniya  (file agents-10-duniya.md)
51. AI, ML, Deep Learning, GenAI: ek ghar ke log -- AI, ML, deep learning, generative AI, LLM, foundation model, rule-based vs learned, discriminative vs generative
52. AI ki kahani aur kism -- Turing test, expert systems, AI winter, ImageNet/2012, 2017 Transformer, ChatGPT; narrow AI, AGI, superintelligence (as debated ideas), what AI can and cannot do
53. Neural network: chhota dimaag -- neuron, weight, bias, layer, activation (ReLU, sigmoid, softmax), forward pass, parameters, hyperparameters
54. Network ko sikhana -- loss, cross-entropy, gradient descent, backpropagation, learning rate, epoch, batch, overfitting, train/validation/test, perplexity
55. NLP, Vision, Speech: AI ki aankh aur kaan -- NLP tasks, NER, sentiment, summarization, translation, computer vision, OCR, speech-to-text, text-to-speech, robotics, recommendation
## Part 11: LLM andar se  (agents-11-andar.md)
56. Tokenizer andar se: BPE -- BPE from scratch, byte-level, WordPiece, Unigram, SentencePiece, vocabulary, special tokens, why Hindi costs more
57. Shabd se vector, aur kram -- embedding layer, positional encoding (sinusoidal, learned), RoPE, why order matters
58. Attention: kaun kisko dekhe -- query, key, value, self-attention, scaled dot-product, causal mask, multi-head, cross-attention, GQA/MQA, flash attention (what it is)
59. Transformer block -- residual connection, layer norm/RMSNorm, feed-forward, GELU/SwiGLU, encoder-only (BERT), decoder-only (GPT), encoder-decoder (T5), logits/LM head, parameter counting
60. Mini GPT: khud banao -- tiny character GPT in torch, trained in seconds, generates text
61. Pre-training: badi padhai -- data collection, cleaning, dedup, contamination, self-supervised, scaling laws, compute/FLOPs, distributed training (idea), mixed precision, emergent behaviour (debated), base vs instruct model, knowledge cutoff, model card
62. Naye dhaanche: MoE aur dost -- mixture of experts, small language models, long context, sliding window, state-space models, multimodal models, diffusion language models, open weights licences
## Part 12: Inference: model se jawab  (agents-12-inference.md)
63. Logits se shabd tak -- inference vs training, logits, softmax, temperature maths, greedy, beam search, sampling, seed, why temperature 0 may still differ, logprobs
64. Top-k, Top-p, Min-p -- all three from scratch, order of filters, repetition penalty, logit bias, recipes per task, reasoning models may not accept these
65. Prefill, decode aur KV cache -- prefill, decode, KV cache from scratch, TTFT, TPOT/ITL, latency vs throughput, tokens per second, cache memory maths
66. Server ki tezi -- static vs continuous batching, paged attention, prefix caching, speculative decoding, parallelism (tensor/pipeline/data), autoscaling
67. Quantization aur GPU memory -- FP32/FP16/BF16/INT8/INT4, quantization from scratch, GPTQ/AWQ/GGUF, VRAM estimate, CPU/GPU/TPU/NPU, quality loss
68. Apne computer par model -- Ollama, llama.cpp, LM Studio, vLLM, SGLang, TGI, Hugging Face Hub, OpenAI-compatible API, cloud API vs self host, on-device
69. Prompt caching aur Batch API -- prompt caching, cache prefix order, batch API, effort/thinking budget, cost calculator
## Part 13: Fine-tuning  (agents-13-finetune.md)
70. Kab fine-tune karein -- prompt vs RAG vs fine-tune decision, transfer learning, full fine-tuning, continued pre-training, instruction tuning, catastrophic forgetting
71. Dataset banana -- quality, chat template, JSONL, splits, dedup, leakage, synthetic data, licences/privacy, labels
72. SFT: sikhane wala loop -- supervised fine-tuning in torch, loss masking, learning rate, epochs, checkpoints, padding, gradient accumulation
73. LoRA aur QLoRA -- PEFT, LoRA from scratch and with peft on a tiny random model, rank, alpha, target modules, QLoRA, adapters, merge, prefix/prompt tuning
74. RLHF aur DPO: pasand sikhao -- reward model, preference pairs, PPO (idea), DPO loss computed, RLAIF, constitutional AI, reward hacking, sycophancy, alignment
75. Reasoning, distillation, merging -- RL with verifiable rewards, GRPO (idea), test-time compute, distillation from scratch, pruning, model merging
76. Jaancho aur live karo -- before/after eval, regression, overfit signs, serving adapters, versioning, rollback, cost
## Part 14: RAG Pro aur Multimodal  (agents-14-rag.md)
77. Chunking: sahi tukde -- fixed, recursive, sentence, semantic, parent-child, late chunking, overlap, metadata, parsing PDFs/tables
78. Vector database andar se -- cosine/dot/euclidean, exact vs ANN, HNSW, IVF, product quantization, recall, metadata filter, pgvector, Qdrant, Milvus, Weaviate, Pinecone, Chroma, FAISS, choosing
79. Hybrid search aur Reranking -- BM25 from scratch, dense vs sparse, RRF, cross-encoder, reranker, ColBERT/late interaction
80. Sawaal ko sudharo -- query rewriting, multi-query, HyDE, decomposition, step-back, contextual retrieval, routing, self-query
81. GraphRAG aur Agentic RAG -- knowledge graph, entities, GraphRAG, agentic RAG, corrective RAG, multi-hop, text-to-SQL, RAG vs long context
82. RAG ki jaanch -- hit rate, recall@k, precision@k, MRR, nDCG, faithfulness, answer relevance, golden set, citations, permissions in RAG, freshness/re-index
83. Photo aur documents -- vision language model, image tokens, CLIP, OCR vs VLM, document AI, multimodal embeddings, image input message shape
84. Diffusion, awaaz aur video -- diffusion from scratch in 2D, latent diffusion, guidance, text-to-image, video generation, STT (Whisper), TTS, voice agent pipeline, realtime, VAD, barge-in, deepfakes and watermarking
## Part 15: Agentic AI  (agents-15-agentic.md)
85. AI Agent, Agentic AI, Workflow: farak -- chatbot, copilot, workflow, AI agent, agentic AI, autonomy levels, when NOT to use an agent
86. Agent ki kism -- simple reflex, model-based reflex, goal-based, utility-based, learning agent, hierarchical, multi-agent; environment (PEAS), one small world with all of them running
87. Workflow ke 5 dhaanche -- prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, reflexion, handoff, supervisor, swarm, blackboard
88. Context engineering -- context budget, write/select/compress/isolate, context rot, lost in the middle, just-in-time retrieval, system prompt altitude, tool result trimming, note taking
89. Harness gehraai 1: niyam aur pehredaar -- permissions (allow/ask/deny), hooks, sandbox, tool registry, settings, audit log, budget limits, stop conditions, loop detection
90. Harness gehraai 2: lambe kaam -- subagents, compaction, checkpoints, durable execution, resume, idempotency, background tasks, task list, verification loop, human approval
91. Skills, MCP aage, A2A -- agent skills (SKILL.md, progressive disclosure), instruction files (AGENTS.md, CLAUDE.md), MCP resources/prompts/sampling/elicitation, tool search, A2A agent card, commands, plugins
92. Computer aur Browser use -- screenshot-action loop, DOM/accessibility tree, risks, when an API is better, a small simulated screen loop
93. Coding agents aur Agent SDKs -- coding agent tools (read, edit, bash, search), spec, tests as feedback, git worktree, code review, Claude Agent SDK, OpenAI Agents SDK, Google ADK, Microsoft Agent Framework, Pydantic AI, smolagents, Vercel AI SDK, choosing
## Part 16: AI asli project mein  (agents-16-production.md)
94. Structured output -- JSON mode, JSON schema, constrained decoding from scratch, Pydantic validation, repair loop, refusals
95. Gateway, fallback, router -- provider adapters, retries, backoff + jitter, circuit breaker, fallback, model routing, rate limits, quotas per user, LiteLLM
96. Cache, kharcha, tezi -- exact cache, semantic cache (and its danger), streaming, parallel calls, token budgets, latency p50/p95, cost per task
97. Evals aur Benchmarks -- golden set, code graders, LLM-as-judge and its biases, pairwise, trajectory eval, pass@k vs pass^k, MMLU, GPQA, HumanEval, SWE-bench, Arena, contamination, online vs offline, A/B
98. Hallucination ka ilaaj -- causes, grounding, citations check, abstain, self-consistency, confidence, verification
99. LLMOps: prompt bhi code hai -- prompt versioning, eval gate in CI, canary, shadow, tracing (OpenTelemetry GenAI), feedback loop, drift, incident, rollback
100. AI ki suraksha: OWASP -- OWASP Top 10 for LLM apps (check current list), indirect prompt injection, data exfiltration, tool poisoning, supply chain, excessive agency, least privilege, defence in layers
101. Zimmedar AI aur kanoon -- bias, fairness, explainability, transparency, copyright, privacy, EU AI Act risk levels, India DPDP Act, NIST AI RMF, human oversight, model cards, environment
102. AI system design -- how to design: requirements, architecture, estimates, failure modes; one worked example; build vs buy; team roles; portfolio and interview tips
Project 16 (Final): Customer Support Agent -- RAG + tools + approval + evals + tracing + cache + FastAPI + Dockerfile + CI file, with a scripted fake model and one adapter for a real one
Then: `## AI Dictionary` (table, one plain line for about 120 terms, A-Z), and `## Aage kya?`

# ML book (ml)   use ```ml blocks. Main algorithms: first plain Python/NumPy, then the library.

## Part 1: ML ki shuruaat  (ml-1-shuru.md; starts with `## Is book ko kaise padhein` and `## Study Plan: tick lagate jao` + {{TICKS}} before `# Part 1`, as in agents-1-shuru.md)
1. ML kya hai -- learning from data, feature, label, model, training, inference, rules vs ML, when NOT to use ML
2. ML ki kism -- supervised (classification, regression), unsupervised, semi-supervised, self-supervised, reinforcement; batch vs online; parametric vs non-parametric; instance vs model based
3. ML project ka raasta -- problem framing, business metric vs ML metric, baseline, data, features, model, evaluate, deploy, monitor, CRISP-DM, roles
4. Pehla model: poora chakkar -- install, scikit-learn fit/predict/score, train_test_split, a baseline (DummyClassifier), first honest result
## Part 2: Zaroori maths  (ml-2-maths.md)
5. Vector aur Matrix -- vector, dot product, norm, matrix multiply, transpose, inverse (idea), eigenvector (picture), broadcasting
6. Derivative aur Gradient -- slope, partial derivative, gradient, chain rule, minimum, learning rate, numeric check
7. Probability aur Bayes -- event, conditional, independence, Bayes theorem, base rate mistake, expected value
8. Distributions -- normal, binomial, Poisson, uniform, long tail, sampling, central limit theorem, entropy
9. Statistics: data ka haal -- mean, median, mode, variance, std, percentile, IQR, correlation, covariance, correlation vs causation, Simpson's paradox
10. Farak asli hai ya kismat -- sampling error, confidence interval, bootstrap, hypothesis test, p-value, t-test, chi-square, type 1/2 error, power, multiple testing
## Part 3: Auzaar  (ml-3-auzaar.md)
11. NumPy -- arrays, shape, axis, masks, vectorization, random generator, reshape
12. Pandas 1: table kholo -- Series, DataFrame, read_csv, loc/iloc, filter, new columns, dtypes, memory, copy-on-write
13. Pandas 2: jodo aur ginto -- groupby, agg, merge, pivot, melt, dates, rolling, method chaining, Polars mention
14. Graph banao -- matplotlib line/bar/scatter/hist/box/heatmap, choosing a chart, misleading charts, seaborn mention
15. Notebook se project tak -- Jupyter, folder layout, functions, config, seeds, virtual env, reproducibility
## Part 4: Data ki taiyaari  (ml-4-data.md)
16. Data kahan se aata hai -- CSV, database, API, logs, labels, annotation, sampling, bias in data, consent, data dictionary, validation of schema
17. EDA: data se dosti -- shape, types, target, distributions, relations, a checklist
18. Khaali khaane -- MCAR/MAR/MNAR, drop, mean/median, KNN/iterative imputer, missing flag
19. Ajeeb number: outliers, dohraav -- z-score, IQR, cap/winsorize, keep or drop, duplicates, inconsistent text
20. Baantna aur Leakage -- train/validation/test, stratify, group split, time split, target leakage, train-test contamination
21. Ek taraf jhuka data -- class imbalance, class_weight, over/undersampling, SMOTE and its limits, threshold, metric choice
## Part 5: Feature Engineering  (ml-5-features.md)
22. Feature kya hai, aur Scaling -- domain features, standard/min-max/robust scaling, which models need it
23. Category ko number banao -- one-hot, ordinal, target encoding with cross-fitting, frequency, hashing, high cardinality, unseen category
24. Number ko badlo -- log, power (Box-Cox/Yeo-Johnson), binning, ratios, clipping
25. Tareekh, text, jagah -- calendar features, cyclical sin/cos, lag, bag of words, TF-IDF, distance
26. Naye feature aur chhantai -- interactions, aggregates, filter/wrapper/embedded selection, mutual information, permutation, multicollinearity/VIF
27. Pipeline: sab ek dor mein -- Pipeline, ColumnTransformer, custom transformer, no leakage, feature store idea, training-serving skew
## Part 6: Regression  (ml-6-regression.md)
28. Linear Regression khud banao -- line, residual, least squares, normal equation, coefficients, assumptions, multiple features
29. Gradient Descent -- loss surface, batch/stochastic/mini-batch, learning rate, convergence, scaling helps
30. Regression ke number -- MAE, MSE, RMSE, R2, adjusted R2, MAPE and its trap, residual plots, prediction interval, quantile
31. Tedhi line: Polynomial, Bias-Variance -- polynomial, underfit/overfit, bias-variance, learning curve, validation curve
32. Ridge, Lasso, ElasticNet -- regularization, L1/L2, alpha, sparse, plus GLM (Poisson) mention
## Part 7: Classification  (ml-7-classification.md)
33. Logistic Regression -- sigmoid, log loss, from scratch, odds, decision boundary, regularization
34. Confusion matrix aur dost -- TP/FP/FN/TN, accuracy trap, precision, recall, F1, F-beta, specificity, MCC, macro/micro
35. Threshold, ROC, PR, Calibration -- ROC-AUC, PR-AUC, cost-based threshold, calibration curve, Platt/isotonic, Brier
36. KNN: padosi se poochho -- distance, k, from scratch, scaling, curse of dimensionality
37. Naive Bayes -- from scratch on spam, Laplace smoothing, Gaussian/Multinomial
38. SVM -- margin, support vectors, C, kernel trick, RBF gamma, when to use
39. Decision Tree -- Gini, entropy, information gain, from scratch split, depth, pruning, regression tree
40. Do se zyada class -- multi-class, one-vs-rest, softmax, multi-label, ordinal, abstain
## Part 8: Ensemble aur Tuning  (ml-8-ensemble.md)
41. Cross-validation -- k-fold, stratified, group, time series, nested CV, variance of the score
42. Bagging aur Random Forest -- bootstrap, from scratch, OOB, feature importance and its trap, extra trees
43. Boosting -- AdaBoost idea, gradient boosting from scratch, learning rate, n_estimators, early stopping
44. XGBoost, LightGBM, CatBoost -- XGBoost run, HistGradientBoosting, differences, main parameters, missing/categorical handling
45. Voting aur Stacking -- hard/soft voting, stacking, out-of-fold, when it is worth it
46. Hyperparameter Tuning -- grid, random, halving, Optuna/Bayesian, search space, AutoML mention, overfitting the validation set
47. Model kyun bola: SHAP -- permutation importance, partial dependence, SHAP, LIME mention, limits, explain to a customer
## Part 9: Unsupervised  (ml-9-unsupervised.md)
48. K-Means -- from scratch, k-means++, elbow, silhouette, limits, naming segments
49. Hierarchical, DBSCAN, GMM -- dendrogram, linkage, eps/min_samples, HDBSCAN, mixture, EM idea
50. PCA -- variance, components, from scratch with SVD, explained variance, when it hurts
51. t-SNE aur UMAP -- what the pictures do and do not say, perplexity
52. Anomaly detection -- z-score, Isolation Forest, LOF, One-Class SVM, evaluation with few labels
53. Saath kya bikta hai -- association rules, support, confidence, lift, Apriori from scratch
## Part 10: Khaas problems  (ml-10-khaas.md)
54. Time series 1: samajhna -- trend, season, noise, lag, autocorrelation, stationarity, naive baseline
55. Time series 2: aage ka andaza -- moving average, exponential smoothing, ARIMA/SARIMA, ML with lags, backtesting, MASE, leakage
56. Recommendation -- popularity, content-based, collaborative, matrix factorization from scratch, implicit feedback, cold start, precision@k, two-tower idea
57. Purana NLP -- cleaning, tokens, n-grams, TF-IDF classifier, word embeddings, topic modeling, when classic beats an LLM
58. Reinforcement Learning -- agent, state, action, reward, bandit, epsilon-greedy, Q-learning from scratch, policy gradient idea, where it is used
59. Kam label mein kaam -- semi-supervised, self-training, self-supervised, active learning, weak supervision, few-shot, federated learning idea
## Part 11: Deep Learning  (ml-11-deep.md)
60. Neural network zero se -- forward, backprop in NumPy, activation, init, gradient check
61. PyTorch -- tensor, autograd, nn.Module, Dataset/DataLoader, training loop, eval mode, device (cpu/mps/cuda)
62. Training ke gur -- SGD/momentum/Adam/AdamW, schedule, dropout, batch norm, weight decay, early stopping, vanishing/exploding gradients, debugging recipe
63. CNN: photo wala -- convolution from scratch, filter, stride, padding, pooling, small CNN on sklearn digits, ResNet idea
64. Transfer learning aur Augmentation -- freeze, fine-tune, augmentation, detection (YOLO) and segmentation (U-Net) ideas
65. RNN, LSTM, Attention -- sequence, hidden state, LSTM/GRU gates, attention, why Transformers won, link to the AI Agents book
66. Autoencoder, VAE, GAN -- compress and rebuild, anomaly use, VAE idea, tiny GAN, link to diffusion
## Part 12: MLOps  (ml-12-mlops.md)
67. Model ko sambhal kar rakho -- joblib, pickle danger, skops, ONNX, versions, model card, signature
68. Model ki API -- FastAPI serving, validation, batch vs online vs streaming, latency, Dockerfile
69. Experiment ka register -- MLflow tracking and registry (local), DVC data versions, lineage
70. ML ki testing aur CI -- data tests, model tests (invariance, directional, minimum), CI file, reproducible training
71. Model budha hota hai: Drift -- data drift, concept drift, PSI from scratch, KS test, alerts, delayed labels
72. Dobara training aur A/B test -- retrain triggers, orchestration (Airflow/Prefect idea), shadow, canary, champion/challenger, A/B with a test
73. Insaaf, privacy, zimmedari -- fairness metrics by group, proxies, privacy, differential privacy idea, documentation, laws
74. ML system design -- framework, two worked examples (fraud, recommendations), interview and portfolio tips, Kaggle vs real work
Project 12 (Final): Churn prediction, raw data to tested, monitored API: data maker, validation, pipeline, tuning, threshold by cost, model card, API, tests, drift report, Dockerfile, CI file
Then `## ML Dictionary` (table, one plain line for about 120 terms, A-Z), and `## Aage kya?`. The Topic Map is added by the editor.

# "Asli Project" part for the old books
File number is not always the part number. Use exactly these. Hints go in `<prefix>-hints-<file number>.md`. `--part=` takes the file number.
The old last chapter `## Aage kya?` moves from the old last file to the end of the new file, updated (this is the only allowed edit in old files, plus fixing facts that are wrong or outdated: list those in the report).

## python: file python-6-asli.md, Part 8 "Asli Project ki Python", chapters 45-53, Revision Test 8, Project 9
45. Files aur folder: pathlib, CSV -- pathlib, csv, encoding, temp files, reading big files line by line
46. Tareekh aur samay -- datetime, timedelta, zoneinfo, ISO format, UTC rule, parsing traps
47. collections, itertools, functools -- Counter, defaultdict, deque, namedtuple, groupby, chain, islice, lru_cache, partial, heapq, Enum
48. Logging: print se aage -- logging levels, handlers, format, rotating file, logging exceptions, JSON logs, never log secrets
49. Command line app -- argparse, sys.exit codes, stdin/stdout, environment variables, .env, config order
50. Project ka dhaancha -- src layout, pyproject.toml, uv, lock file, ruff, mypy, pre-commit, README, entry points, semantic version
51. Internet se baat -- httpx/requests, timeout, status, retry with backoff (tenacity), pagination, sessions, secrets
52. Testing pro -- fixtures, parametrize, mock, monkeypatch, tmp_path, coverage, property test with hypothesis, what to test
53. Pandas se pehli mulaqat, aur Python tez kaise ho -- Pandas basics (link to the ML book), profiling with cProfile/timeit, slots, generators, when to use which
Project 9: a packaged CLI tool (reads CSV, calls an API through a local test server, retries, logs, config, tests, ruff and mypy clean)

## fastapi: file fastapi-2-asli.md, Part 3 "Production API", chapters 16-23, Revision Test 3, Project 3
16. Settings aur lifespan -- pydantic-settings, .env, lifespan start/stop, app factory
17. PostgreSQL + SQLAlchemy 2 -- engine, session dependency, models, relationships, N+1, async note, pool
18. Alembic: database ka itihaas -- autogenerate, upgrade/downgrade, safe migrations
19. JWT login aur roles -- password hashing, access + refresh token, expiry, OAuth2 password flow, roles/scopes, logout/rotation
20. Middleware, CORS, rate limit -- request id, timing, CORS explained, rate limit in Redis, security headers, error format
21. File upload, WebSocket, streaming -- upload checks, WebSocket room, SSE streaming (for LLM answers), background tasks vs queue
22. Redis cache aur queue -- cache-aside, TTL, invalidation, idempotency key, a small job queue, Celery/arq mention
23. Docker, deploy, nazar -- Dockerfile, workers, health/ready, structured logs, metrics, CI file, checklist
Project 3: multi-user notes/orders API with all of this, tested

## java: file java-8-asli.md, Part 8 "Asli Project ki Java", chapters 50-55, Revision Test 8, Project 8
50. Logging: SLF4J aur Logback -- levels, parameterized logs, MDC, config
51. Big-O aur sahi collection -- cost of list/map/set operations, choosing, measuring, common slow code
52. Saaf code: SOLID aur refactoring -- five rules with before/after, naming, small methods, immutability, code smells
53. Gradle, Maven aage, quality tools -- Gradle vs Maven, multi-module, dependency conflicts, Checkstyle/SpotBugs/JaCoCo
54. Config, CLI aur jar -- properties/env, args, runnable jar, jlink/jpackage, GraalVM mention
55. Tezi aur gadbad dhoondna -- profiling with JFR, heap/thread dump, memory leak example, GC choice, JMH idea
Project 8: a layered inventory app (files + SQLite, logging, tests, config, jar)

## spring: file spring-6-asli.md, Part 6 "Asli Project", chapters 24-30, Revision Test 6, Project 6
24. OpenAPI: apne aap docs -- springdoc, describing endpoints, generated client idea, API versioning
25. CORS, rate limit, security headers -- CORS, CSRF when, Bucket4j or own filter, idempotency key
26. File upload aur download -- multipart, checks, storage (disk vs S3), streaming
27. Google se login: OAuth2 aur OIDC -- flows in simple words, Spring Security client/resource server, roles
28. Redis ke saath Spring -- cache, session, lock, pitfalls
29. Metrics, logs, trace -- Micrometer, Prometheus endpoint, structured logs, correlation id, tracing, alerts
30. CI/CD aur release -- GitHub Actions file, image build, profiles per environment, Flyway in deploy, zero downtime, Spring AI mention
Project 6: order service ready for production

## jsts: file jsts-7-asli.md, Part 7 "Asli Project ke Auzaar", chapters 35-41, Revision Test 7, Project 7
35. Regex: text mein pattern -- basics, groups, named groups, flags, replace, catastrophic backtracking, when not
36. Debounce, throttle, cancel -- debounce, throttle, AbortController, race conditions, retry, concurrency limit
37. Testing: Vitest -- unit tests, mocks, fake timers, coverage, TDD small example
38. Tooling: Vite, ESLint, Prettier -- package.json scripts, bundling, tree shaking, lint, format, source maps, semver, lock file, husky/lint-staged
39. Browser ki suraksha -- XSS, CSRF, CORS, CSP, cookies vs localStorage, same-origin, supply chain
40. Performance aur memory -- event loop blocking, memory leaks, DOM cost, Web Workers, Core Web Vitals, DevTools
41. TypeScript asli project mein -- strict settings, declaration files, branded types, discriminated errors/Result, project references, monorepo basics, publishing a package
Project 7: a small typed npm library with tests, lint, build and CI file

## db: file db-7-asli.md, Part 7 "Asli Project ka Database", chapters 35-41, Revision Test 7, Project 7
35. Redis: tez register -- strings, hashes, lists, sets, sorted sets, TTL, streams, persistence, eviction (use ```redis)
36. Cache ke nuskhe -- cache-aside, write-through, invalidation, stampede, hot key, lock, rate limit, leaderboard
37. Connection pool aur ORM -- pool size, PgBouncer, SQLAlchemy, N+1, raw SQL vs ORM, transactions in code
38. Dheemi query ka ilaaj -- pg_stat_statements, EXPLAIN ANALYZE cases, composite/partial/covering index, keyset pagination, bloat, vacuum
39. Bina band kiye migration -- expand-contract, adding NOT NULL, CREATE INDEX CONCURRENTLY, backfill in batches, lock_timeout
40. Backup drill, security, audit -- pg_dump/restore test, PITR idea, roles, row level security, audit table, PII
41. DynamoDB, warehouse, search -- choosing (key-value, wide-column, OLAP, search, graph), DynamoDB thinking, ETL/ELT, star schema, CAP in simple words
Project 7: a shop database that survives growth (seed data, slow queries fixed, cache, migration, RLS)

## node: file node-5-asli.md, Part 5 "Asli Project", chapters 21-27, Revision Test 5, Project 5
21. API ka naksha: OpenAPI -- contract, Zod to OpenAPI, versioning, pagination, errors (RFC 9457), idempotency
22. ORM: Drizzle aur Prisma -- schema, queries, relations, migrations, when raw SQL (run Drizzle if installed; Prisma norun)
23. Queue: BullMQ + Redis -- jobs, retries, backoff, delayed, dead letter, idempotent worker, graceful stop
24. Google se login: OAuth aur OIDC -- PKCE flow with a small fake provider, sessions vs JWT, refresh rotation
25. GraphQL aur gRPC: kab -- GraphQL schema/resolver, N+1 and DataLoader, limits, gRPC/tRPC idea, choosing
26. Observability -- pino, request id with AsyncLocalStorage, metrics with prom-client, OpenTelemetry, health
27. Bada project ka dhaancha -- layers, config, dependency injection by hand, monorepo, feature folders, ADR, code review checklist
Project 5: order backend with queue, cache, docs, tests, metrics

## react: file react-6-asli.md, Part 6 "Asli Project", chapters 31-37, Revision Test 6, Project 6
31. Server state: TanStack Query -- query keys, stale time, mutation, optimistic update, infinite list, vs Server Components
32. Client state: Zustand -- store, selectors, persist, vs Context vs Redux Toolkit, URL as state
33. Bade forms: React Hook Form + Zod -- schema, errors, field arrays, multi-step, accessibility
34. Design system: Tailwind aur components -- Tailwind basics, variants, shadcn idea, dark mode, tokens, Storybook
35. i18n, tareekh, paisa -- Intl, translations, plural, locale routes, RTL
36. Poora test: Playwright aur MSW -- pyramid, component test, API mock, E2E (norun if no browser package), visual, a11y test
37. Live ke baad -- error tracking, Web Vitals, feature flags, analytics with consent, bundle analysis, CI file
Project 6: an admin dashboard

# DevOps book (devops), files devops-1..devops-8, first file starts with the two intro chapters like agents-1-shuru.md
## Part 1: Neev (devops-1-neev.md)
1. DevOps kya hai -- dev vs ops, pipeline picture, environments, DORA metrics, roles (DevOps, SRE, platform)
2. Linux: server ka ghar -- files, permissions, users, processes, signals, systemd, logs, disk, env, ssh keys, cron
3. Shell script -- variables, exit codes, set -euo pipefail, loops, pipes, grep/sed/awk, shellcheck, idempotent scripts
4. Network aur internet -- IP, port, DNS, TCP/UDP, HTTP, TLS, firewall, NAT, load balancer, curl/dig debugging
5. YAML, JSON, config, secrets -- YAML traps, 12-factor, env files, secret managers, rotation
## Part 2: Git aur GitHub best practices (devops-2-git.md)
6. Git andar se -- commit, tree, HEAD, index, branch as pointer, reflog, .gitignore, git objects shown live
7. Branch, merge, rebase, squash -- fast-forward, 3-way merge, rebase, squash, cherry-pick, golden rule of rebase, which one when
8. Conflict aur galti sudharna -- resolving, rerere, revert vs reset vs restore, stash, bisect, recovered lost commit, leaked secret steps
9. Team ka tareeka: branch strategy -- trunk-based, GitHub Flow, GitFlow, short branches, feature flags, release branches, monorepo
10. Pull Request aur review -- small PR, description template, review etiquette, checklist, draft, CODEOWNERS, auto-merge, merge queue, stacked PRs
11. GitHub ko surakshit rakho -- rulesets/protected branches, required checks, signed commits, Dependabot, secret scanning, CodeQL, 2FA, least privilege tokens, environments
12. Commit, version, release -- Conventional Commits, SemVer, tags, changelog, releases, issues, projects, labels, docs (README, CONTRIBUTING, LICENSE, ADR)
## Part 3: CI/CD Pipeline (devops-3-pipeline.md)
13. CI: har push par jaanch -- workflow, event, job, step, runner, action, first CI file checked by actionlint
14. Tez aur pakki pipeline -- cache, matrix, needs, concurrency, artifacts, reusable workflow, composite action, path filters, services (Postgres/Redis), flaky tests
15. Pipeline ki suraksha -- secrets, OIDC to cloud, permissions, pin actions by SHA, pull_request_target danger, SBOM, image scan, provenance
16. CD: apne aap deploy -- environments, approvals, build once promote many, migrations step, smoke test, rollback job
17. Deploy ke tareeke -- recreate, rolling, blue-green, canary, feature flag, dark launch, simulated in Python, choosing
18. Doosre pipeline tools -- GitLab CI, Jenkins, Argo CD/GitOps, comparing concepts
## Part 4: Docker (devops-4-docker.md)
19. Container kya hai -- image, container, layer, registry, VM vs container, lifecycle commands
20. Achhi Dockerfile -- multi-stage, layer cache, .dockerignore, non-root, HEALTHCHECK, small images, for Python/Node/Java
21. Compose: poora app ek command mein -- services, networks, volumes, depends_on health, dev vs prod
22. Container ki suraksha aur debugging -- scanning, limits, secrets, logs, exec, common errors (OOMKilled, port, permission)
23. Nginx, HTTPS, domain -- reverse proxy, TLS with ACME, load balancing, static files, caching, websockets, Caddy/Traefik mention
## Part 5: Redis, Cache, Queue (devops-5-redis.md)
24. Cache kahan-kahan -- browser, CDN, proxy, app, database; Cache-Control, ETag, invalidation, what never to cache
25. Redis asli kaam mein -- data types quickly, TTL, cache-aside in code, session, rate limiter (token bucket), distributed lock and its limits, pub/sub, streams
26. Cache ki bimariyan -- stampede, penetration, avalanche, hot key, stale data, eviction, memory, fixes with code
27. Redis production mein -- persistence RDB/AOF, replication, Sentinel, Cluster, monitoring, security, Valkey mention
28. Queue aur events -- why queues, at-least-once, idempotent consumer, retry, dead letter, outbox pattern, RabbitMQ vs Kafka vs SQS, Kafka words (topic, partition, offset, consumer group)
## Part 6: Kubernetes aur Terraform (devops-6-k8s.md)
29. Kubernetes kya hai -- why, cluster, node, pod, deployment, service, reconcile loop (small Python simulation), when NOT
30. App ko Kubernetes par -- manifests, ConfigMap, Secret, Ingress/Gateway API, probes, requests/limits, namespaces
31. Badhna aur sambhalna -- HPA, rolling update, PDB, StatefulSet, Job/CronJob, Helm, Kustomize, debugging table (CrashLoopBackOff, ImagePullBackOff, Pending)
32. Terraform: server code se -- provider, resource, state, plan/apply, variables, modules, remote state, drift, import (use the real terraform binary with local/null style providers if they work offline, else norun + terraform fmt)
## Part 7: Nazar aur bharosa (devops-7-nazar.md)
33. Logs, metrics, traces -- three pillars, structured logs, RED/USE, percentiles, OpenTelemetry
34. Prometheus aur Grafana -- counter/gauge/histogram live with prometheus-client, PromQL basics, dashboards, cardinality
35. SLO, alert, on-call -- SLI/SLO/SLA, error budget, good alerts, runbook
36. Gadbad ho gayi: incident -- roles, steps, communication, rollback first, blameless postmortem, chaos testing
37. DevSecOps -- shift left, SAST/DAST/SCA, least privilege, patching, backups 3-2-1, restore drill, zero trust idea, OWASP Top 10 short
38. Load test aur capacity -- load/stress/soak, k6/Locust idea, small load test in Python, bottleneck, Little's law, cost
## Part 8: System design aur final (devops-8-final.md)
39. System design ke tukde -- scaling up/out, stateless, load balancer, CDN, read replica, sharding, cache, queue, CAP, consistency
40. Monolith, modular monolith, microservices -- choosing, API gateway, service discovery, circuit breaker, saga, versioning
41. Doosre zaroori tech -- Elasticsearch/OpenSearch, S3 style storage, gRPC, GraphQL, WebSocket, serverless, edge, service mesh, feature flag tools; one line when to use each
42. Do design poore karo -- URL shortener and chat/notification system with estimates and failure modes
43. Naukri ke pehle 90 din -- local setup, reading a big codebase, tickets, estimates, asking for help, docs, using AI coding tools safely, interview checklist
Project 8 (Final): One app from PR to production: repo layout, rules, CI, image, compose, k8s, deploy, metrics, runbook; every file validated with a tool where possible
Then `## DevOps Dictionary` and `## Aage kya?`

# AWS book (aws), files aws-1..aws-6, first file starts with the two intro chapters. Everything runs on moto or is norun; say so honestly in the intro. No real account.
## Part 1: Shuruaat (aws-1-shuru.md)
1. Cloud kya hai -- region, AZ, edge, shared responsibility, pay as you go, IaaS/PaaS/SaaS, Azure/GCP name map
2. Account ko surakshit kholo -- root user, MFA, IAM Identity Center, budgets, billing alarm, free tier facts (check), tags
3. IAM: kaun kya kar sakta hai -- user, group, role, policy JSON, evaluation logic, least privilege, assume role, access keys danger
4. CLI aur boto3 -- profiles, regions, pagination, waiters, errors, retries, moto for tests
## Part 2: Server aur Network (aws-2-server.md)
5. EC2 -- instance types, AMI, key pair, SSM Session Manager, user data, pricing kinds (on-demand, spot, savings)
6. VPC -- subnet public/private, route table, internet/NAT gateway, security group vs NACL, endpoints, NAT cost trap
7. Load Balancer aur Auto Scaling -- ALB/NLB, target group, health check, launch template, scaling policy
8. Route 53, ACM, CloudFront -- DNS records, certificates, CDN, cache behaviour, WAF
## Part 3: Data (aws-3-data.md)
9. S3 -- bucket, object, block public access, presigned URL, versioning, lifecycle, storage classes, encryption, events
10. RDS aur Aurora -- engine, Multi-AZ vs replica, backup, parameter group, proxy, connection from app, cost
11. DynamoDB -- partition/sort key, access patterns, GSI, conditional write, TTL, streams, single-table idea
12. ElastiCache, EFS, EBS, Backup -- choosing storage, Redis/Valkey, snapshots
## Part 4: Bina server ke (aws-4-serverless.md)
13. Lambda -- handler, triggers, cold start, memory, timeout, layers, concurrency, idempotency
14. API Gateway -- HTTP vs REST API, routes, auth, throttling, CORS, Lambda proxy event
15. SQS, SNS, EventBridge -- queue, topic, bus, DLQ, visibility timeout, fan-out, FIFO
16. Step Functions -- states, retry, wait for human, vs code
17. Cognito aur Secrets Manager -- user pool, tokens, secrets, Parameter Store, KMS
## Part 5: Containers, code se infra, nazar (aws-5-containers.md)
18. ECR, ECS, Fargate -- task definition, service, roles, logs, rolling deploy, App Runner status (check), EKS when
19. Terraform se AWS -- provider, VPC/S3/Lambda, state in S3, modules; CloudFormation/CDK/SAM compared
20. CI/CD: GitHub se AWS -- OIDC role, build and push image, deploy ECS/Lambda, rollback (actionlint)
21. CloudWatch, X-Ray, CloudTrail -- logs, metrics, alarms, dashboards, audit, GuardDuty, Config
22. Bedrock aur AI on AWS -- models by API, Knowledge Bases, Agents/AgentCore (check names), guardrails, SageMaker, cost traps
## Part 6: Expert ki soch (aws-6-expert.md)
23. Well-Architected -- six pillars with a small checklist tool
24. Kharcha kam karo -- cost explorer, right sizing, savings, S3 lifecycle, NAT/egress traps, calculator in Python with fake rates
25. Bachao aur wapas lao -- RTO/RPO, backup/restore, pilot light, warm standby, multi-region
26. Teen architecture -- static site, three-tier app, serverless/event app, choosing; certification and interview map
Project 6 (Final): AI agent backend on AWS: API Gateway + Lambda or Fargate, DynamoDB, S3, SQS, secrets, alarms, Terraform, CI, tests with moto
Then `## AWS Dictionary` and `## Aage kya?`

# DSA book (dsa), Python, files dsa-1..dsa-6, first file starts with the two intro chapters
Every chapter: idea by drawing (text), build from scratch, the standard library way, cost table, 2-3 worked interview problems (own wording), how to recognise it.
## Part 1: Soch (dsa-1-soch.md)
1. DSA kyun, aur Big-O -- counting steps, O(1) to O(2^n), best/worst/average, space, amortized
2. Problem hal karne ka tareeka -- understand, examples, brute force, improve, test, edge cases, talk aloud
3. Array aur list -- memory, dynamic array, insert/delete cost, in-place, prefix sum, Kadane
4. String -- immutability, palindrome, anagram, building strings, simple pattern matching, KMP idea
5. Hashing -- hash table from scratch, collisions, set/dict patterns, two-sum, frequency map
## Part 2: Patterns (dsa-2-patterns.md)
6. Two pointers -- opposite ends, fast/slow, dedupe, three-sum
7. Sliding window -- fixed, variable, at most k
8. Stack -- from scratch, brackets, monotonic stack, expression evaluation, undo
9. Queue, Deque -- circular queue, BFS preview, sliding window maximum
10. Linked list -- singly/doubly, reverse, cycle, merge, LRU cache
11. Bits aur ganit -- binary, AND/OR/XOR tricks, GCD, primes sieve, modular power, overflow note
## Part 3: Dhoondna aur Sajana (dsa-3-sort.md)
12. Recursion -- base case, call stack, memo preview, tail recursion note
13. Sorting 1 -- bubble, selection, insertion, stability
14. Sorting 2 -- merge, quick, heap, counting/radix, Timsort, custom key
15. Binary search -- template, bounds, on answer, rotated array
16. Backtracking -- subsets, permutations, N-Queens, sudoku, pruning
17. Greedy aur Intervals -- when greedy is right, activity selection, merge intervals, sweep line
## Part 4: Ped (dsa-4-ped.md)
18. Binary tree -- traversal, depth, level order, diameter, LCA
19. Binary search tree -- insert/delete/search, balance, AVL/red-black idea, validate
20. Heap -- from scratch, heapq, top-k, median stream, merge k lists
21. Trie -- insert/search/prefix, autocomplete
22. Segment tree, Fenwick tree -- range queries, when needed
## Part 5: Graph (dsa-5-graph.md)
23. Graph kya hai -- list/matrix, BFS, DFS, components, grid as graph
24. Topological sort aur cycle -- Kahn, DFS colours, course schedule
25. Sabse chhota raasta -- Dijkstra, Bellman-Ford, Floyd-Warshall, 0-1 BFS, A* idea
26. Union-Find aur MST -- path compression, Kruskal, Prim
## Part 6: Dynamic Programming aur interview (dsa-6-dp.md)
27. DP 1 -- memo vs table, stairs, coin change, house robber, state and transition
28. DP 2 -- knapsack, LCS, edit distance, LIS, grid paths, partition
29. DSA asli project mein -- LRU cache, rate limiter, autocomplete, diff, bloom filter, consistent hashing, where Python/DBs use them
30. Interview ka map -- pattern table, 8-week plan, how to talk, mock interview walk-through, common mistakes
Project 6 (Final): Mini search engine: tokenizer, inverted index, ranking with heap, trie autocomplete, typo correction with edit distance, LRU cache, tests, complexity report
Then `## DSA Dictionary` and `## Aage kya?`
