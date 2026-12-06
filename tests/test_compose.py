from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_local_network_and_initialization_contract() -> None:
    configuration = yaml.safe_load((ROOT / "infra/docker-compose.dev.yml").read_text())
    services = configuration["services"]
    for name in ["db", "redis", "minio"]:
        assert not services[name].get("ports")
    for name in ["api", "web", "dex", "jaeger", "prometheus"]:
        assert all(port.startswith("127.0.0.1:") for port in services[name]["ports"])
    assert services["api"]["depends_on"]["db-init"]["condition"] == "service_completed_successfully"
    assert (
        services["api"]["depends_on"]["storage-init"]["condition"]
        == "service_completed_successfully"
    )
    for name in ["api", "acquire", "process", "supervisor", "jobs", "forecasts"]:
        assert "DATABASE_ADMIN_URL" not in services[name]["environment"]
        assert "MINIO_ROOT_PASSWORD" not in services[name]["environment"]
    for name in ["acquire", "process", "supervisor", "jobs", "forecasts"]:
        assert not services[name].get("ports")


def test_local_stack_runs_the_postgresql_queue_without_celery() -> None:
    # Stage 5 (ADR-0077, ADR-0078): the ingestion pool (acquire, process, supervisor) and the
    # jobs worker join the stack; the queues are PostgreSQL, there is no Celery and no broker.
    text = (ROOT / "infra/docker-compose.dev.yml").read_text()
    services = yaml.safe_load(text)["services"]
    assert "worker" not in services
    assert "celery" not in text.lower()
    assert set(services) == {
        "db",
        "redis",
        "minio",
        "db-init",
        "storage-init",
        "api",
        "web",
        "acquire",
        "process",
        "supervisor",
        "jobs",
        "forecasts",
        "dex",
        "jaeger",
        "prometheus",
    }
    # Only the acquire service may hold the upstream credential, and live ingestion is opt-in.
    for name in ["process", "supervisor", "jobs", "forecasts", "api", "web"]:
        assert "ARGOVIS_API_KEY" not in services[name].get("environment", {})
    assert services["acquire"]["environment"]["ARGOVIS_API_KEY"] == "${ARGOVIS_API_KEY:-}"
    assert services["acquire"]["environment"]["FLOATCHAT_LIVE_INGESTION_ENABLED"] == (
        "${FLOATCHAT_LIVE_INGESTION_ENABLED:-false}"
    )
    for name in ["process", "supervisor", "jobs", "forecasts"]:
        assert services[name]["environment"]["FLOATCHAT_LIVE_INGESTION_ENABLED"] == "false"
    assert services["forecasts"]["environment"]["JOBS_QUEUES"] == "forecast"
    for name in ["acquire", "process", "supervisor", "jobs", "forecasts"]:
        assert services[name]["command"][:2] == ["python", "scripts/dev_worker.py"]
        assert services[name]["mem_limit"]
        assert services[name]["depends_on"]["db-init"]["condition"] == (
            "service_completed_successfully"
        )


def test_the_dev_stack_logs_in_through_dex_until_a_provider_is_set() -> None:
    # Stage 7 (ADR-0087): the API's provider values default to the local issuer and are
    # overridable; the issuer image is pinned by digest and health-checked; the web waits for it.
    services = yaml.safe_load((ROOT / "infra/docker-compose.dev.yml").read_text())["services"]
    environment = services["api"]["environment"]
    assert environment["OIDC_ISSUER"] == "${OIDC_ISSUER:-http://localhost:5556/dex}"
    assert environment["OIDC_AUDIENCE"] == "${OIDC_AUDIENCE:-floatchat-web}"
    assert environment["OIDC_CLIENT_ID"] == "${OIDC_CLIENT_ID:-floatchat-web}"
    assert environment["OIDC_CONNECTION"] == "${OIDC_CONNECTION:-}"
    assert "=>http://dex:5556/dex" in environment["OIDC_URL_REWRITE"]
    assert "@sha256:" in services["dex"]["image"]
    assert services["dex"]["healthcheck"]
    assert services["web"]["depends_on"]["dex"]["condition"] == "service_healthy"
    config = yaml.safe_load((ROOT / "infra/dex/config.yaml").read_text())
    assert config["issuer"] == "http://localhost:5556/dex"
    assert config["oauth2"]["passwordConnector"] == "local"
    assert [client["id"] for client in config["staticClients"]] == ["floatchat-web"]
    assert all(client["public"] for client in config["staticClients"])
    assert "secret" not in str(config["staticClients"]).lower()


def test_observability_services_are_a_profile_and_every_service_exports() -> None:
    # Stage 7 (ADR-0090): Jaeger and Prometheus are pinned, bounded and optional (--lean);
    # the API and every worker name themselves and point at the two receivers.
    services = yaml.safe_load((ROOT / "infra/docker-compose.dev.yml").read_text())["services"]
    for name in ["jaeger", "prometheus"]:
        assert services[name]["profiles"] == ["observability"]
        assert "@sha256:" in services[name]["image"] and services[name]["mem_limit"]
    assert "--web.enable-otlp-receiver" in services["prometheus"]["command"]
    for name in ["api", "acquire", "process", "supervisor", "jobs", "forecasts"]:
        environment = services[name]["environment"]
        assert environment["OTEL_SERVICE_NAME"] == f"floatchat-{name}"
        assert environment["OTEL_EXPORTER_OTLP_TRACES_ENDPOINT"].startswith("http://jaeger:4318")
        assert "/api/v1/otlp/v1/metrics" in environment["OTEL_EXPORTER_OTLP_METRICS_ENDPOINT"]
    rules = yaml.safe_load((ROOT / "infra/observability/alerts.yml").read_text())
    names = [rule["alert"] for group in rules["groups"] for rule in group["rules"]]
    assert names == [
        "IngestionStale",
        "QueueAgeHigh",
        "JobFailureSpike",
        "LlmStructuredOutputFailures",
    ]
