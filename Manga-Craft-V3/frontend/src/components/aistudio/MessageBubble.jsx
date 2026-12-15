function MessageBubble({ message, isStreaming = false }) {
  const isUser = message.role === 'user';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} group`}>
      <div
        className={`max-w-[80%] rounded-xl px-4 py-3 ${
          isUser
            ? 'bg-[var(--accent)] text-white'
            : 'bg-[var(--bg-surface)] text-[var(--text-primary)] border border-[var(--border)]'
        }`}
      >
        <p className="text-sm whitespace-pre-wrap break-words leading-relaxed">
          {message.panel_file_path && (
            <img
              src={`http://localhost:8000/${message.panel_file_path}`}
              alt="Attached panel"
              className="w-40 h-40 object-cover rounded-lg mb-2 border border-black/10"
            />
          )}
          {message.content}
          {isStreaming && (
            <span className="inline-block w-2 h-4 ml-0.5 align-middle bg-[var(--accent)] animate-pulse" />
          )}
        </p>
        <p className={`text-xs mt-2 opacity-60 ${
          isUser ? 'text-white/60' : 'text-[var(--text-secondary)]'
        }`}>
          {new Date(message.created_at).toLocaleTimeString([], { 
            hour: '2-digit', 
            minute: '2-digit' 
          })}
        </p>
      </div>
    </div>
  );
}

export default MessageBubble;
