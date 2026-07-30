<script lang="ts">
  import { onMount } from 'svelte'
  import { connectToBroker, connected, tableIds, totalTables, tablesById, placeOrder } from './lib/mqtt'
  import TableCard from './lib/TableCard.svelte'
  import OrderModal from './lib/OrderModal.svelte'
  import type { TableState } from './lib/types'

  onMount(() => {
    connectToBroker()
  })

  let orderModalTableId: number | null = null

  function openOrderModal(tableId: number): void {
    orderModalTableId = tableId
  }

  function closeOrderModal(): void {
    orderModalTableId = null
  }

  function confirmOrder(food: string): void {
    if (orderModalTableId !== null) {
      placeOrder(orderModalTableId, food)
    }
    closeOrderModal()
  }

  function fallbackTable(id: number): TableState {
    return { tableId: id, status: 'AVAILABLE', food: null, etaSeconds: null, updatedAt: 0 }
  }

  $: tableList = $tableIds.map((id) => $tablesById[id] ?? fallbackTable(id))
</script>

<div class="app">
  <header class="app-header">
    <div class="brand">
      <span class="mark">OR</span>
      <div>
        <h1>Osensa Restaurant</h1>
        <p class="subtitle">
          Total tables: <strong>{$totalTables || '—'}</strong>
        </p>
      </div>
    </div>
    <span class="conn-pill" class:online={$connected}>
      <span class="conn-dot"></span>
      {$connected ? 'Connected' : 'Connecting…'}
    </span>
  </header>

  <main class="grid">
    {#each tableList as table (table.tableId)}
      <TableCard {table} onOrder={() => openOrderModal(table.tableId)} />
    {/each}
    {#if tableList.length === 0}
      <p class="loading">Loading tables…</p>
    {/if}
  </main>
</div>

{#if orderModalTableId !== null}
  <OrderModal tableId={orderModalTableId} onConfirm={confirmOrder} onCancel={closeOrderModal} />
{/if}

<style>
  .app {
    max-width: 980px;
    margin: 0 auto;
    padding: 2.25rem 1.25rem 3rem;
  }

  .app-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 1rem;
    flex-wrap: wrap;
    margin-bottom: 2rem;
  }

  .brand {
    display: flex;
    align-items: center;
    gap: 0.9rem;
  }

  .mark {
    display: grid;
    place-items: center;
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    font-weight: 700;
    font-size: 0.9rem;
    letter-spacing: 0.02em;
    box-shadow: 0 4px 10px var(--accent-shadow);
  }

  h1 {
    margin: 0;
    font-size: 1.6rem;
    letter-spacing: -0.01em;
  }

  .subtitle {
    margin: 0.15rem 0 0;
    color: var(--text-muted);
    font-size: 0.9rem;
  }

  .conn-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.4rem 0.8rem;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--border);
    font-size: 0.85rem;
    font-weight: 600;
    color: #a15c00;
  }

  .conn-pill.online {
    color: #1c6b43;
  }

  .conn-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: currentColor;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
    gap: 1.1rem;
  }

  .loading {
    color: var(--text-muted);
  }
</style>
