## Alernatives considered
- Layered architecture: NWB readers and sorters may differ greatly. The dependency of business logic on the data layer, would require to write a lot of different code and specific for each reader and sorter. 
- C#: even though the developer is more skilled in it than in Python, the spike sorting world is developed in Python. Thus, one would require to still load Python packages within the C# code. Two languages means two toolchains, harder packaging and harder debugging.
