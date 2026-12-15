# Training, post-training and RL · NOT_RUN

For supervised steps, hold data order, precision, optimizer and global batch constant; separate useful tokens from padding. For RL, break rollout, reward evaluation and policy update into timed stages. Compare time and memory at fixed evaluation quality, tracking failed episodes and stale-policy samples. No trainer or RL environment is included.
