# Technology decisions

| Area | Choice | Reason |
| --- | --- | --- |
| Web UI | Next.js App Router, TypeScript, Tailwind CSS | Accessible React foundation with route-level layouts. |
| Server state | TanStack Query | Typed cache boundary for Phase 2 APIs. |
| Forms | React Hook Form + Zod | Accessible form handling and shared validation patterns. |
| Icons | Lucide React | Consistent, labelled SVG icon set. |
| API | FastAPI + Pydantic + SQLAlchemy | Planned Phase 2 implementation; Python runtime is currently unavailable. |
| Data | PostgreSQL + PostGIS | Required persistent and spatial data foundation. |
| Maps | MapLibre GL JS | Open-source map renderer planned for Phase 3. |
| AI | PyTorch/OpenCV, optional YOLO/ONNX | Planned only after model licensing and evaluation review. |

No paid maps or hosted services are required for local development.
