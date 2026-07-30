// Mirrors backend/src/restaurant_backend/topics.py - keep both in sync.
export const CONFIG_TOPIC = 'restaurant/config'
export const TABLE_STATE_TOPIC_FILTER = 'restaurant/table/+/state'

export function tableOrderTopic(tableId: number): string {
  return `restaurant/table/${tableId}/order`
}

export function parseTableIdFromStateTopic(topic: string): number | null {
  const parts = topic.split('/')
  if (parts.length !== 4 || parts[0] !== 'restaurant' || parts[1] !== 'table' || parts[3] !== 'state') {
    return null
  }
  const tableId = Number(parts[2])
  return Number.isInteger(tableId) ? tableId : null
}
