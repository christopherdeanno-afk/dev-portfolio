# Import Speed / Streaming Benchmarks

Status: **ACTIVE DEVELOPMENT BENCHMARK AREA**

Pass 02 activates `benchmark_streaming_reader.py` to measure the top-level JSON streaming reader using generated records.

The benchmark deliberately measures parser throughput and `tracemalloc` peak Python allocation only. It does not measure total process RSS, source-custody copy cost, SQLite storage cost, or real provider exports.

Recorded Pass 02 result is in `PASS_02_STREAMING_READER_BENCHMARK.json`.
