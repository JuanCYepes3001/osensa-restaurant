<script lang="ts">
  import type { TableState } from './types'

  export let table: TableState
  export let onOrder: () => void

  const statusLabel: Record<TableState['status'], string> = {
    AVAILABLE: 'Available',
    ORDER_TAKEN: 'Order Taken',
    ORDER_COMPLETE: 'Order Complete',
  }
</script>

<article class="card status-{table.status.toLowerCase()}">
  <header class="card-header">
    <h2>Table {table.tableId}</h2>
    <span class="badge"><span class="badge-dot"></span>{statusLabel[table.status]}</span>
  </header>

  {#if table.status !== 'AVAILABLE' && table.food}
    <p class="food">Order: {table.food}</p>
  {:else}
    <p class="food placeholder">No active order</p>
  {/if}

  <button type="button" class="order-btn" disabled={table.status !== 'AVAILABLE'} on:click={onOrder}>
    ORDER
  </button>
</article>

<style>
  .card {
    position: relative;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: var(--surface);
    padding: 1.25rem;
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
    display: flex;
    flex-direction: column;
    gap: 0.75rem;
    overflow: hidden;
    transition: transform 150ms ease, box-shadow 150ms ease;
  }

  .card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 20px rgba(20, 24, 32, 0.08);
  }

  .card::before {
    content: '';
    position: absolute;
    inset: 0 0 auto 0;
    height: 4px;
    background: var(--accent-color);
  }

  .status-available {
    --accent-color: #8b93a3;
  }

  .status-order_taken {
    --accent-color: #e0a300;
  }

  .status-order_complete {
    --accent-color: #22a35d;
  }

  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 0.5rem;
  }

  h2 {
    margin: 0;
    font-size: 1.1rem;
    white-space: nowrap;
  }

  .badge {
    display: inline-flex;
    align-items: center;
    gap: 0.4rem;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    padding: 0.3rem 0.65rem;
    border-radius: 999px;
    background: var(--badge-bg);
    color: var(--badge-fg);
    white-space: nowrap;
  }

  .badge-dot {
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: currentColor;
  }

  .status-available .badge {
    --badge-bg: #e4e9f0;
    --badge-fg: #45526b;
  }

  .status-order_taken .badge {
    --badge-bg: #fdecc8;
    --badge-fg: #8a5a00;
  }

  .status-order_complete .badge {
    --badge-bg: #d9f2e3;
    --badge-fg: #1c6b43;
  }

  .food {
    margin: 0;
    font-size: 0.9rem;
    color: var(--text-muted);
    min-height: 1.2em;
  }

  .food.placeholder {
    font-style: italic;
    opacity: 0.7;
  }

  .order-btn {
    margin-top: auto;
    padding: 0.65rem 1rem;
    border: none;
    border-radius: 8px;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    font-weight: 600;
    letter-spacing: 0.02em;
    cursor: pointer;
    transition: transform 100ms ease, box-shadow 100ms ease, filter 100ms ease;
  }

  .order-btn:hover:not(:disabled) {
    filter: brightness(1.06);
    box-shadow: 0 6px 14px var(--accent-shadow);
  }

  .order-btn:active:not(:disabled) {
    transform: scale(0.98);
  }

  .order-btn:disabled {
    background: var(--border);
    color: var(--text-muted);
    cursor: not-allowed;
  }
</style>
