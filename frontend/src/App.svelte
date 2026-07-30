<script lang="ts">
  import { onMount } from 'svelte'
  import { connectToBroker, tableIds, totalTables, tablesById, placeOrder } from './lib/mqtt'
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

<header class="site-header">
  <div class="site-header-inner">
    <h1>Osensa Restaurant</h1>
  </div>
</header>

<div class="app">
  <p class="subtitle">
    Total tables: <strong>{$totalTables || '—'}</strong>
  </p>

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
  .site-header {
    background: var(--accent);
    border-bottom: 4px solid var(--accent-2);
  }

  .site-header-inner {
    max-width: 1100px;
    margin: 0 auto;
    padding: 1.5rem 1.5rem;
  }

  h1 {
    margin: 0;
    color: #fff;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -0.01em;
  }

  .app {
    max-width: 1100px;
    margin: 0 auto;
    padding: 1.75rem 1.5rem 3rem;
  }

  .subtitle {
    margin: 0 0 1.5rem;
    color: var(--text-muted);
    font-size: 0.95rem;
  }

  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 1.5rem;
  }

  .loading {
    color: var(--text-muted);
  }
</style>
