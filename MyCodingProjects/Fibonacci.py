def fibonacci_sequence(n: int) -> list[int]:
    if n <= 0:
        return []
    elif n == 1:
        return [0]
    
    sequence = [0, 1]
    
    for i in range(2, n):
        sequence.append(sequence[-1] + sequence[-2])
        
    return sequence


print(fibonacci_sequence(25))