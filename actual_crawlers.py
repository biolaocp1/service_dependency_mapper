
"""
Production crawler integration points.

1. Kubernetes / Backstage / service repos
   - enumerate deployments/services/catalog entities
   - fetch mounted/configured dependency metadata, env vars, Helm values
   - parse explicit service URLs and DB connections

2. API gateway
   - Kong Admin API, Envoy config dump, ingress/ALB route exports
   - map route -> backend service

3. Message systems
   - Kafka Admin API: topics, producers when telemetry/config available, consumer groups
   - RabbitMQ: exchanges, bindings, queues, consumers
   - SQS/SNS: subscriptions and producers from IaC/config

4. Database metadata
   - migrations/ORM ownership plus pg_stat_statements or audit telemetry
   - map service -> read/write table separately
   - schema-only grants are weaker evidence than observed query access, so preserve source/confidence

Recommended edge record:
  src, dst, kind, detail, source, observed_at, confidence

Run discovery read-only. Store graph snapshots and diff them so newly introduced dependencies are
visible in CI/release review.
"""
