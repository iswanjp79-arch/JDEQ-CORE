import math
import random
from collections import defaultdict

def total_probability_evidence(prior, likelihood, false_positive_rate):
    if not (0 <= prior <= 1 and 0 <= likelihood <= 1 and 0 <= false_positive_rate <= 1):
        raise ValueError("Probabilities must be in [0, 1]")
    evidence = likelihood * prior + false_positive_rate * (1 - prior)
    if evidence == 0:
        raise ValueError("Evidence is zero")
    return evidence

def bayes_posterior(prior, likelihood, false_positive_rate):
    evidence = total_probability_evidence(prior, likelihood, false_positive_rate)
    return (likelihood * prior) / evidence

class NaiveBayesClassifier:
    def __init__(self, smoothing=1.0):
        if smoothing < 0:
            raise ValueError("Smoothing must be >= 0")
        self.smoothing = smoothing
        self.classes = set()
        self.class_word_counts = defaultdict(lambda: defaultdict(int))
        self.class_total_words = defaultdict(int)
        self.vocab = set()
        self.class_doc_counts = defaultdict(int)
        self.total_docs = 0

    def train(self, documents, labels):
        if len(documents) != len(labels):
            raise ValueError("Documents and labels must have equal length")
        if not documents:
            raise ValueError("Training data cannot be empty")

        for doc, label in zip(documents, labels):
            self.classes.add(label)
            self.class_doc_counts[label] += 1
            self.total_docs += 1
            for word in doc:
                self.vocab.add(word)
                self.class_word_counts[label][word] += 1
                self.class_total_words[label] += 1

    def _class_log_prior(self, label):
        return math.log(self.class_doc_counts[label] / self.total_docs)

    def predict_log_proba(self, document):
        if not self.classes:
            raise ValueError("Classifier not trained")

        log_probs = []
        classes_list = sorted(list(self.classes))
        V = len(self.vocab)

        for c in classes_list:
            log_prob = self._class_log_prior(c)
            total_words_c = self.class_total_words[c]
            for word in document:
                if word not in self.vocab:
                    continue
                count_w_c = self.class_word_counts[c][word]
                if self.smoothing == 0 and count_w_c == 0:
                    log_prob += float('-inf')
                else:
                    prob = (count_w_c + self.smoothing) / (total_words_c + self.smoothing * V)
                    log_prob += math.log(prob)
            log_probs.append(log_prob)

        max_log = max(log_probs)
        if max_log == float('-inf'):
            return {c: float('-inf') for c in classes_list}

        sum_exp = sum(math.exp(lp - max_log) for lp in log_probs)
        log_sum_exp = max_log + math.log(sum_exp)

        return {c: lp - log_sum_exp for c, lp in zip(classes_list, log_probs)}

    def predict(self, document):
        log_probs = self.predict_log_proba(document)
        if all(v == float('-inf') for v in log_probs.values()):
            raise ValueError("All class probabilities are -inf")
        # Tie break by alphabetical order
        best_class = max(sorted(log_probs.keys()), key=lambda c: log_probs[c])
        return best_class

    def top_words(self, class_name, n=5):
        if class_name not in self.classes:
            raise ValueError("Unknown class")
        word_probs = []
        total_words_c = self.class_total_words[class_name]
        V = len(self.vocab)
        for word in self.vocab:
            count_w_c = self.class_word_counts[class_name][word]
            if self.smoothing == 0 and count_w_c == 0:
                continue
            prob = (count_w_c + self.smoothing) / (total_words_c + self.smoothing * V)
            word_probs.append((word, prob))
        # sort by prob desc, then word asc
        word_probs.sort(key=lambda x: (-x[1], x[0]))
        return word_probs[:n]

def mle_bernoulli_estimate(k, n):
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    if not isinstance(k, int) or k < 0 or k > n:
        raise ValueError("k must be an integer between 0 and n")
    return k / n

def map_beta_binomial_estimate(k, n, alpha, beta):
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    if not isinstance(k, int) or k < 0 or k > n:
        raise ValueError("k must be an integer between 0 and n")
    if alpha <= 0 or beta <= 0:
        raise ValueError("alpha and beta must be > 0")
    a_prime = alpha + k
    b_prime = beta + n - k
    if a_prime > 1 and b_prime > 1:
        return (a_prime - 1) / (a_prime + b_prime - 2)
    else:
        raise ValueError("MAP_NOT_UNIQUE_OR_BIMODAL")

def beta_binomial_update(a, b, successes, failures):
    if a <= 0 or b <= 0:
        raise ValueError("a and b must be > 0")
    if not isinstance(successes, int) or not isinstance(failures, int) or successes < 0 or failures < 0:
        raise ValueError("successes and failures must be non-negative integers")
    return (a + successes, b + failures)

def estimate_prob_b_gt_a(beta_a, beta_b, samples, rng):
    if not isinstance(samples, int) or samples <= 0:
        raise ValueError("samples must be a positive integer")
    if rng is None:
        raise ValueError("rng must be provided")
    a_alpha, a_beta = beta_a
    b_alpha, b_beta = beta_b
    if a_alpha <= 0 or a_beta <= 0 or b_alpha <= 0 or b_beta <= 0:
        raise ValueError("Beta parameters must be > 0")

    count = 0
    for _ in range(samples):
        val_a = rng.betavariate(a_alpha, a_beta)
        val_b = rng.betavariate(b_alpha, b_beta)
        if val_b > val_a:
            count += 1
    return count / samples
