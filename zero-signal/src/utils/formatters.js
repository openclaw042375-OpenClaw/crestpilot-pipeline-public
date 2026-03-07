export const formatDuration = (seconds) => {
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}m ${secs}s`;
};

export const formatTokens = (tokens) => tokens.toLocaleString();

export const formatDate = (date) => new Date(date).toLocaleString();