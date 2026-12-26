import random

def softmax(logits, temperature):
    scaled = [x / temperature for x in logits]
    m = max(scaled)
    exps = [2.718281828459045 ** (x - m) for x in scaled]
    total = sum(exps)
    return [e / total for e in exps]

def sample(probs, rng):
    r, acc = rng.random(), 0.0
    for word, p in probs:
        acc += p
        if r <= acc:
            return word
    return probs[-1][0]

words = ['是', '像', '有', '的']
logits = [2.6, 2.4, 1.2, 0.6]
for t in (0.2, 1.0):
    probs = list(zip(words, softmax(logits, t)))
    rng = random.Random(42)
    picks = [sample(probs, rng) for _ in range(20)]
    print('t=%.1f 概率：' % t, ' '.join('%s=%.2f' % (w, p) for w, p in probs))
    print('t=%.1f 采样：' % t, ' '.join(picks))
