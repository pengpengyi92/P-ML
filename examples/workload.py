"""A small trusted workload for the external process example."""

if __name__ == "__main__":
    sum(i * i for i in range(1_000_000))
