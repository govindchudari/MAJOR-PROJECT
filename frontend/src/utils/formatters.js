/**
 * Utility functions for safely parsing and formatting forensic data
 */

export function formatContent(content) {
  if (!content) return 'No content payload';
  if (typeof content === 'string') return content;
  if (typeof content === 'object') {
    // If it's a known artifact schema with body/text
    if (content.body) return content.body;
    if (content.message_body) return content.message_body;
    if (content.raw_text) return content.raw_text;
    if (content.text) return content.text;
    if (content.transcript) return content.transcript;
    if (content.command) return content.command;
    if (content.query) return content.query;
    if (content.description) return content.description;

    // Otherwise format key: value pairs cleanly
    return Object.entries(content)
      .map(([k, v]) => {
        const valStr = typeof v === 'object' ? JSON.stringify(v) : String(v);
        return `${k.replace(/_/g, ' ')}: ${valStr}`;
      })
      .join(' • ');
  }
  return String(content);
}

export function formatEntities(entities) {
  if (!entities) return [];
  if (Array.isArray(entities)) {
    return entities.map(e => ({
      type: e.entity_type || 'ENTITY',
      value: e.value || String(e)
    }));
  }
  if (typeof entities === 'object') {
    const list = [];
    Object.entries(entities).forEach(([k, vals]) => {
      if (Array.isArray(vals)) {
        vals.forEach(v => list.push({ type: k, value: String(v) }));
      } else {
        list.push({ type: k, value: String(vals) });
      }
    });
    return list;
  }
  return [];
}
