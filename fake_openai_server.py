#!/usr/bin/env python3
"""
Fake OpenAI-compatible HTTP server that streams SSE responses.
Simulates a large LLM response for testing purposes.
"""

import argparse
import json
import time
import uuid
from http.server import HTTPServer, BaseHTTPRequestHandler

PORT = 4000
CHUNK_SIZE = 64  # default characters per chunk

# Large text to stream - arbitrary preamble followed by JSON with Resume data
LARGE_RESPONSE = """I've analyzed the resume document thoroughly and will now provide a comprehensive extraction of the candidate's information. Let me walk through my analysis process step by step.

First, I examined the various sections of the resume including contact information, work history, and technical competencies. The well-organized nature of this document reveals a candidate with extensive experience across multiple domains. Upon careful consideration of all relevant factors, including career progression, technical depth, and professional achievements, I've synthesized the following structured response.

Before presenting the final structured output, it's worth noting that this analysis involved parsing multiple sections including the header with personal details, the chronological work experience section, and the comprehensive skills inventory. Each of these areas contributes important data points that inform the overall candidate profile.

The methodology employed in this extraction follows a systematic approach: initial document parsing, entity recognition, relationship mapping, data normalization, and finally structured presentation. This ensures comprehensive coverage while maintaining data integrity throughout the response.

Additionally, I've validated the extracted information against common resume formats and standardized the output to provide a clean and reliable data structure that can be easily consumed by downstream systems.

```json
{
  "name": "Alexandra Chen",
  "email": "alexandra.chen@techprofessional.dev",
  "experience": [
    "Senior Software Architect at CloudScale Technologies (2021-Present): Leading the design and implementation of distributed microservices architecture serving over 50 million daily active users. Spearheaded the migration from monolithic legacy systems to event-driven architecture using Apache Kafka and Kubernetes, resulting in 40% improvement in system reliability and 60% reduction in deployment time. Architected real-time data processing pipelines handling 2 million events per second with sub-millisecond latency requirements. Established technical standards and best practices adopted across 12 engineering teams comprising 150+ developers. Mentored senior engineers on system design principles, distributed systems patterns, and cloud-native development methodologies.",
    "Staff Engineer at FinanceFlow Systems (2018-2021): Designed and built high-frequency trading platform processing $2 billion in daily transaction volume with 99.999% uptime requirements. Implemented sophisticated caching strategies using Redis clusters that reduced database load by 75% and improved API response times from 200ms to 15ms. Led security initiative to achieve SOC 2 Type II and PCI DSS compliance, including implementation of end-to-end encryption, comprehensive audit logging, and automated vulnerability scanning. Developed custom observability platform integrating distributed tracing, metrics aggregation, and intelligent alerting that reduced mean time to detection from 45 minutes to under 2 minutes.",
    "Senior Software Engineer at DataDriven Analytics (2015-2018): Built scalable machine learning infrastructure supporting 500+ data scientists running thousands of concurrent experiments. Designed feature store architecture enabling real-time feature serving with p99 latency under 10ms for production ML models. Implemented automated ML pipeline orchestration using Apache Airflow, reducing model deployment time from weeks to hours. Created comprehensive data quality framework that automatically detected schema drift, data anomalies, and pipeline failures before they impacted downstream consumers.",
    "Software Engineer at WebScale Innovations (2012-2015): Developed core e-commerce platform components handling 100,000 concurrent users during peak traffic events including Black Friday and holiday sales. Implemented search and recommendation engine using Elasticsearch that improved product discovery metrics by 35% and increased average order value by 22%. Built real-time inventory management system synchronizing stock levels across 500+ retail locations with eventual consistency guarantees. Contributed to open-source projects including performance optimizations for popular web frameworks adopted by thousands of production applications.",
    "Junior Developer at StartupHub Ventures (2010-2012): Full-stack development of customer-facing web applications using modern JavaScript frameworks and RESTful API design. Participated in agile development processes including sprint planning, daily standups, code reviews, and retrospectives. Gained foundational experience in database design, version control workflows, automated testing practices, and continuous integration pipelines."
  ],
  "skills": [
    "Programming Languages: Expert proficiency in Python with deep knowledge of asyncio, type hints, and performance optimization techniques. Advanced Java development including Spring Boot, JVM tuning, and garbage collection optimization. Production experience with Go for high-performance microservices and CLI tooling. TypeScript and modern JavaScript for full-stack web development. Rust for systems programming and WebAssembly applications. SQL mastery across PostgreSQL, MySQL, and distributed databases.",
    "Cloud Platforms and Infrastructure: Extensive AWS experience including EC2, EKS, Lambda, DynamoDB, S3, SQS, SNS, Kinesis, and CloudFormation for infrastructure as code. Google Cloud Platform expertise with GKE, BigQuery, Pub/Sub, Cloud Functions, and Dataflow for stream processing. Azure proficiency including AKS, Cosmos DB, Event Hubs, and Azure DevOps. Multi-cloud architecture design and implementation for high availability and disaster recovery scenarios.",
    "Distributed Systems and Architecture: Deep expertise in microservices design patterns including service mesh with Istio, API gateway implementation, circuit breakers, and bulkhead isolation. Event-driven architecture using Apache Kafka, RabbitMQ, and cloud-native messaging services. Distributed consensus understanding including Raft and Paxos algorithms. CAP theorem practical applications and consistency model selection for different use cases.",
    "Container Orchestration and DevOps: Kubernetes administration and application deployment including custom operators, Helm chart development, and GitOps workflows with ArgoCD. Docker containerization best practices including multi-stage builds, security hardening, and image optimization. CI/CD pipeline design using GitHub Actions, Jenkins, and GitLab CI with comprehensive testing stages and deployment strategies including blue-green and canary releases.",
    "Data Engineering and Storage: Relational database design and optimization including indexing strategies, query tuning, and replication configuration. NoSQL databases including MongoDB, Cassandra, and Redis for different data access patterns. Data warehouse architecture with Snowflake and BigQuery. Stream processing frameworks including Apache Flink and Spark Streaming for real-time analytics.",
    "Observability and Site Reliability: Comprehensive monitoring implementation using Prometheus, Grafana, and custom dashboards. Distributed tracing with Jaeger and OpenTelemetry for request flow visualization. Centralized logging with ELK stack and structured log analysis. SLO definition and error budget management. Incident response procedures and post-mortem facilitation.",
    "Security and Compliance: OAuth 2.0 and OpenID Connect implementation for authentication flows. Role-based and attribute-based access control system design. Encryption implementation including TLS configuration, key management, and secrets handling with HashiCorp Vault. Security compliance frameworks including SOC 2, PCI DSS, HIPAA, and GDPR requirements.",
    "Machine Learning Operations: ML model deployment and serving infrastructure using TensorFlow Serving and custom prediction services. Feature engineering pipelines and feature store implementation. Model monitoring for drift detection and performance degradation. A/B testing frameworks for model comparison and gradual rollout strategies.",
    "Technical Leadership: Architecture review board participation and technical decision documentation using ADRs. Engineering team mentorship and career development guidance. Technical interview process design and candidate evaluation. Cross-functional collaboration with product, design, and business stakeholders. Open source contribution and community engagement."
  ]
}
```

This structured output provides a comprehensive resume extraction while maintaining the requested format with detailed experience entries and categorized skills."""


class FakeOpenAIHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")

    def do_POST(self):
        if self.path == "/v1/chat/completions":
            self.handle_chat_completions()
        else:
            self.send_error(404, "Not Found")

    def do_GET(self):
        if self.path == "/v1/models":
            self.handle_models()
        else:
            self.send_error(404, "Not Found")

    def handle_models(self):
        """Return a fake models list."""
        response = {
            "object": "list",
            "data": [
                {"id": "gpt-4", "object": "model", "owned_by": "fake-openai"},
                {"id": "gpt-3.5-turbo", "object": "model", "owned_by": "fake-openai"},
            ]
        }
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())

    def handle_chat_completions(self):
        """Handle streaming chat completions."""
        content_length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(content_length)

        try:
            request_data = json.loads(body) if body else {}
        except json.JSONDecodeError:
            request_data = {}

        stream = request_data.get("stream", False)
        model = request_data.get("model", "gpt-4")

        if stream:
            self.send_streaming_response(model)
        else:
            self.send_non_streaming_response(model)

    def send_streaming_response(self, model: str):
        """Send SSE streaming response."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()

        chat_id = f"chatcmpl-{uuid.uuid4().hex[:24]}"
        created = int(time.time())

        # Stream each character (or small chunks) as separate SSE events
        text = LARGE_RESPONSE

        for i in range(0, len(text), CHUNK_SIZE):
            chunk = text[i:i + CHUNK_SIZE]

            data = {
                "id": chat_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": model,
                "choices": [
                    {
                        "index": 0,
                        "delta": {"content": chunk},
                        "finish_reason": None
                    }
                ]
            }

            self.wfile.write(f"data: {json.dumps(data)}\n\n".encode())
            self.wfile.flush()

        # Send finish message
        finish_data = {
            "id": chat_id,
            "object": "chat.completion.chunk",
            "created": created,
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "delta": {},
                    "finish_reason": "stop"
                }
            ]
        }
        self.wfile.write(f"data: {json.dumps(finish_data)}\n\n".encode())
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()

    def send_non_streaming_response(self, model: str):
        """Send non-streaming response."""
        response = {
            "id": f"chatcmpl-{uuid.uuid4().hex[:24]}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model,
            "choices": [
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": LARGE_RESPONSE
                    },
                    "finish_reason": "stop"
                }
            ],
            "usage": {
                "prompt_tokens": 10,
                "completion_tokens": len(LARGE_RESPONSE.split()),
                "total_tokens": 10 + len(LARGE_RESPONSE.split())
            }
        }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(response).encode())


def main():
    global CHUNK_SIZE

    parser = argparse.ArgumentParser(description="Fake OpenAI-compatible HTTP server for testing")
    parser.add_argument(
        "--chunk-size", "-c",
        type=int,
        default=64,
        help="Characters per chunk in streaming responses (default: 64)"
    )
    args = parser.parse_args()

    CHUNK_SIZE = args.chunk_size

    server = HTTPServer(("0.0.0.0", PORT), FakeOpenAIHandler)
    print(f"Fake OpenAI server running on http://localhost:{PORT}")
    print(f"Chunk size: {CHUNK_SIZE} characters")
    print(f"Endpoints:")
    print(f"  POST /v1/chat/completions  - Chat completions (supports streaming)")
    print(f"  GET  /v1/models            - List models")
    print()
    print("Example usage with curl:")
    print(f'  curl http://localhost:{PORT}/v1/chat/completions \\')
    print('    -H "Content-Type: application/json" \\')
    print('    -d \'{"model": "gpt-4", "stream": true, "messages": [{"role": "user", "content": "Hello"}]}\'')
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
        server.shutdown()


if __name__ == "__main__":
    main()
