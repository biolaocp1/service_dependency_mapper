# Service Dependency Mapper

Builds a dependency graph from infrastructure/configuration evidence rather than a manually
maintained spreadsheet.

## Typed graph

Nodes:
- services
- API routes
- message topics/queues
- database tables

Edges:
- `CALLS`
- `ROUTES_TO`
- `PUBLISHES`
- `DELIVERS_TO`
- `WRITES`
- `READ_BY`

Keeping edge types matters because "service A calls service B" has a different breaking-change
relationship from "A and B both touch table X".

## Discovery sources

The production crawler contract supports:
- Kubernetes deployments / Helm values / Backstage/service catalogs
- service configuration and environment variables
- Kong/Envoy/Ingress/ALB routes
- Kafka/RabbitMQ/SQS/SNS metadata
- migration/ORM metadata plus database query/audit telemetry

Overlapping observations are merged rather than counted twice.

## Circular dependencies

Cycle detection runs on a derived service-flow graph:
- direct caller -> callee
- publisher -> subscriber through a topic
- table writer -> table reader

This finds cycles that are invisible if you inspect HTTP calls alone.

## Blast radius

For a breaking service change, the simulator walks:
- callers of that service
- topics and tables produced/written by it
- subscribers/readers of those resources
- transitive callers/resources of newly impacted services

Each affected entity includes:
- depth
- dependency type
- one propagation path
- owning teams where known

For a database table change, start directly from `table:<schema.table>` and traverse its readers,
then their callers and downstream produced resources.

## Production use

Run crawlers read-only every 15-60 minutes, persist graph snapshots, and diff consecutive versions.
Use the blast-radius command in CI/release review to identify impacted teams before a breaking
change is deployed.

The included run uses a controlled 200-service topology because no actual fleet configuration
exports were available here. Its cycles and blast-radius counts are synthetic.
