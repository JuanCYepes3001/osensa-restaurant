export type TableStatus = 'AVAILABLE' | 'ORDER_TAKEN' | 'ORDER_COMPLETE'

export interface TableState {
  tableId: number
  status: TableStatus
  food: string | null
  etaSeconds: number | null
  updatedAt: number
}

export interface RestaurantConfig {
  totalTables: number
  tableIds: number[]
}
