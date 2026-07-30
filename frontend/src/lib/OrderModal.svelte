<script lang="ts">
  export let tableId: number
  export let onConfirm: (food: string) => void
  export let onCancel: () => void

  let food = ''

  function submit(): void {
    const trimmed = food.trim()
    if (!trimmed) return
    onConfirm(trimmed)
  }

  function handleKeydown(event: KeyboardEvent): void {
    if (event.key === 'Escape') onCancel()
  }
</script>

<svelte:window on:keydown={handleKeydown} />

<div class="overlay">
  <div class="modal" role="dialog" aria-modal="true" aria-label={`New order for table ${tableId}`}>
    <h2>New Order &mdash; Table {tableId}</h2>
    <label for="food-input">What would you like to order?</label>
    <input
      id="food-input"
      type="text"
      bind:value={food}
      maxlength="120"
      placeholder="e.g. Burger and fries"
      on:keydown={(e) => e.key === 'Enter' && submit()}
    />
    <div class="actions">
      <button type="button" class="secondary" on:click={onCancel}>Cancel</button>
      <button type="button" class="primary" on:click={submit} disabled={!food.trim()}>Confirm Order</button>
    </div>
  </div>
</div>

<style>
  .overlay {
    position: fixed;
    inset: 0;
    background: rgba(20, 24, 32, 0.55);
    backdrop-filter: blur(2px);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 1rem;
    z-index: 10;
  }

  .modal {
    background: var(--surface);
    border-radius: 12px;
    padding: 1.5rem;
    width: 100%;
    max-width: 360px;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
    display: flex;
    flex-direction: column;
    gap: 0.6rem;
  }

  h2 {
    margin: 0 0 0.25rem;
    font-size: 1.15rem;
  }

  label {
    font-size: 0.85rem;
    color: var(--text-muted);
  }

  input {
    padding: 0.6rem 0.75rem;
    border: 1px solid var(--border);
    border-radius: 8px;
    font-size: 1rem;
    background: var(--surface);
    color: var(--text);
    transition: border-color 120ms ease, box-shadow 120ms ease;
  }

  input:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px var(--accent-shadow);
  }

  .actions {
    display: flex;
    justify-content: flex-end;
    gap: 0.5rem;
    margin-top: 0.5rem;
  }

  button {
    padding: 0.6rem 1.1rem;
    border-radius: 8px;
    font-weight: 600;
    cursor: pointer;
    border: 1px solid transparent;
    transition: transform 100ms ease, filter 100ms ease;
  }

  button:active {
    transform: scale(0.98);
  }

  .primary {
    background: linear-gradient(135deg, var(--accent), var(--accent-2));
    color: #fff;
    border-color: transparent;
  }

  .primary:hover:not(:disabled) {
    filter: brightness(1.06);
  }

  .primary:disabled {
    background: var(--border);
    border-color: var(--border);
    color: var(--text-muted);
    cursor: not-allowed;
  }

  .secondary {
    background: transparent;
    color: var(--text-muted);
    border-color: var(--border);
  }

  .secondary:hover {
    background: var(--bg);
  }
</style>
