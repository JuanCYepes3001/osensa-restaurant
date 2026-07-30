import mqtt, { type MqttClient } from 'mqtt'
import { writable } from 'svelte/store'
import type { RestaurantConfig, TableState } from './types'
import { CONFIG_TOPIC, TABLE_STATE_TOPIC_FILTER, parseTableIdFromStateTopic, tableOrderTopic } from './topics'

const MQTT_URL = import.meta.env.VITE_MQTT_WS_URL ?? 'ws://localhost:9001/mqtt'

export const connected = writable(false)
export const tableIds = writable<number[]>([])
export const totalTables = writable(0)
export const tablesById = writable<Record<number, TableState>>({})

let client: MqttClient | null = null

export function connectToBroker(): void {
  if (client) return

  client = mqtt.connect(MQTT_URL, {
    reconnectPeriod: 2000,
    clientId: `restaurant-web-${Math.random().toString(16).slice(2)}`,
  })

  client.on('connect', () => {
    connected.set(true)
    client?.subscribe(CONFIG_TOPIC, { qos: 1 })
    client?.subscribe(TABLE_STATE_TOPIC_FILTER, { qos: 1 })
  })

  client.on('reconnect', () => connected.set(false))
  client.on('close', () => connected.set(false))
  client.on('error', (err) => console.error('MQTT error', err))

  client.on('message', (topic, payload) => {
    if (topic === CONFIG_TOPIC) {
      const config = JSON.parse(payload.toString()) as RestaurantConfig
      tableIds.set(config.tableIds)
      totalTables.set(config.totalTables)
      return
    }

    const tableId = parseTableIdFromStateTopic(topic)
    if (tableId === null) return

    const state = JSON.parse(payload.toString()) as TableState
    tablesById.update((current) => ({ ...current, [tableId]: state }))
  })
}

export function placeOrder(tableId: number, food: string): void {
  if (!client) return
  const payload = JSON.stringify({ food, clientOrderId: crypto.randomUUID() })
  client.publish(tableOrderTopic(tableId), payload, { qos: 1 })
}
