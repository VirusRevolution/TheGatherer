<script>
	import { post } from '../lib/api.svelte';

	let { batch, onSave } = $props();
	let saving = $state(false);
	let error = $state('');

	const fields = [
		['batch_prep_date', 'Preparation date', 'datetime-local'],
		['cell_culture_passage', 'Cell culture passage'],
		['material_type', 'Material type'],
		['material_volume', 'Material volume (mL)', 'number', '1'],
		['physical_state', 'Physical state'],
		['reconstitution_method', 'Reconstitution method'],
		['culture_medium', 'Culture medium'],
		['antibiotics', 'Antibiotics'],
		['titer', 'Titer', 'number', 'any'],
		['storage_spec', 'Storage specification'],
		['contamination', 'Contamination'],
		['treatment', 'Treatment'],
		['identity_methods', 'Identity methods'],
		['notes', 'Notes'],
	];

	async function saveBatch(event) {
		event.preventDefault();
		if (saving) return;
		const data = Object.fromEntries([...new FormData(event.currentTarget)].filter(([, value]) => value !== ''));
		saving = true;
		error = '';
		try {
			const response = await post(`infection/batches/${encodeURIComponent(batch.id)}`, data);
			if (!response.ok) throw new Error(`Could not save infection batch (${response.status}).`);
			onSave(await response.json());
		} catch (cause) {
			error = cause.message;
		} finally {
			saving = false;
		}
	}
</script>

<h2>Add infection batch</h2>
<form onsubmit={saveBatch}>
	<span>Batch</span><span>{batch.id}</span>
	<label for="infection-batch-number">Infection batch number</label>
	<input id="infection-batch-number" name="batch_number" maxlength="255" required />
	{#each fields as [name, label, type, step] (name)}
		<label for={name}>{label}</label>
		<input id={name} {name} type={type ?? 'text'} {step} />
	{/each}
	<span></span><button disabled={saving}>Create infection batch</button>
	{#if error}<p class="warn" role="alert">{error}</p>{/if}
</form>

<style>
	form { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; max-height: 65vh; overflow-y: auto; }
</style>