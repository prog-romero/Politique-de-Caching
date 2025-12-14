
import random
import math

class FIFO:
    def __init__(self, _state, _capacity):
        self.state = _state
        self.capacity = _capacity

    def insert(self, file, position):
        if position == -1:
            self.state.append(file)
        else:
            self.state.insert(position, file)
    
    def evict(self, position):
        self.state.pop(position)
    
    def move(self, file, position):
        self.state.remove(file)                  # move file to the front
        self.state.insert(position, file)        

    # First-In, First-Out (FIFO)
    def policy(self, file):
        if file in self.state:                         # if cache hit
            pass                                        # do nothing
        else:                                           # if cache miss
            if len(self.state) == self.capacity:      # if cache is full
                self.evict(0)                         # evict the file at the rear
            self.insert(file, -1)                       # insert file at the front

class LFU:
    def __init__(self, _state, _capacity, _catalog_size):
        self.state = _state
        self.capacity = _capacity
        self.catalog_size = _catalog_size

        self.counter = {i: 1 for i in self.state}

    def insert(self, file, position):
        if position == -1:
            self.state.append(file)
        else:
            self.state.insert(position, file)
    
    def evict(self, position):
        self.state.pop(position)
    
    def move(self, file, position):
        self.state.remove(file)                  # move file to the front
        self.state.insert(position, file)        

    def policy(self, file):
        if file in self.state:                          # if cache hit
            self.counter[file] += 1
        else:                                           
            if len(self.state) == self.capacity:     
                f_out = min(self.counter, key=self.counter.get)
                del self.counter[f_out]
                self.evict(self.state.index(f_out))                         
            self.insert(file, -1)   
            self.counter[file] = 1                    

class LRU:
    def __init__(self, _state, _capacity):
        self.state = _state
        self.capacity = _capacity

    def insert(self, file, position):
        if position == -1:
            self.state.append(file)
        else:
            self.state.insert(position, file)
    
    def evict(self, position):
        self.state.pop(position)
    
    def move(self, file, position):
        self.state.remove(file)                  # move file to the front
        self.state.insert(position, file)        

    def policy(self, file):
        if file in self.state:                               # if cache hit
            self.move(file, -1)                         # move file to the front
        else:                                           # if cache miss
            if len(self.state) == self.capacity:      # if cache is full
                self.evict(0)                         # evict the file at the front
            self.insert(file, -1)                       # insert file at the rear

class QLRU:
    def __init__(self, _state, _capacity, _q):
        self.state = _state
        self.capacity = _capacity
        self.q = _q

    def insert(self, file, position):
        if position == -1:
            self.state.append(file)
        else:
            self.state.insert(position, file)
    
    def evict(self, position):
        self.state.pop(position)
    
    def move(self, file, position):
        self.state.remove(file)                  
        self.state.insert(position, file)        

    def policy(self, file):
        if file in self.state:                               
            self.move(file, -1)                        
        else:  
            if random.uniform(0,1) < self.q:                                         
                if len(self.state) == self.capacity:      
                    self.evict(0)                         
                self.insert(file, -1)                       



class Romero_Tchiaze:
    
    def __init__(self, _state, _capacity, q=0.01, gamma=0.99995, beta=0.001):
        # cache data structures
        self.cache = list(_state)[:]
        self.set_cache = set(self.cache)
        self.capacity = _capacity
        self.q = q
        self.gamma = gamma
        self.beta = beta

        # history: file -> [last_time, decayed_score, total_count]
        self.global_time = 0
        self.history = {}
        for f in self.cache:
            self.history[f] = [0, 1.0, 1]

    def update_history(self, file):
        if file not in self.history:
            # first time seen
            self.history[file] = [self.global_time, 1.0, 1]
            return
        last_time, decayed, total = self.history[file]
        delta = self.global_time - last_time
        decayed = (decayed * (self.gamma ** delta)) + 1.0
        total = total + 1
        self.history[file] = [self.global_time, decayed, total]

    def get_current_score(self, file):
        if file not in self.history:
            return 0.0
        last_time, decayed, total = self.history[file]
        delta = self.global_time - last_time
        decayed_now = decayed * (self.gamma ** delta)
        return decayed_now + (self.beta * total)

    def policy(self, file):
        # advance time and update history every request
        self.global_time += 1
        self.update_history(file)

        if file in self.set_cache:
            # cache hit: nothing else to do
            return
        # cache miss: probabilistic insertion
        if random.random() < self.q:
            if len(self.cache) >= self.capacity:
                victim = None
                min_score = float('inf')
                for cached in self.cache:
                    s = self.get_current_score(cached)
                    if s < min_score:
                        min_score = s
                        victim = cached
                if victim is not None:
                    self.cache.remove(victim)
                    self.set_cache.remove(victim)
            if file not in self.set_cache:
                self.cache.append(file)
                self.set_cache.add(file)