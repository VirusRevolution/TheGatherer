<!--
	This form can be used to
	- either create a new BATCH
	- or edit an existing BATCH

	The behavior depends on the batch_id property:

	If it is passed, the data of the existing BATCH will be loaded and can be edited.
	If it is missing, the form will create a new BATCH

-->
<script>
	import { formDraft } from '../lib/formDraft.svelte.js';
	import { get, post } from '../lib/api.svelte';

	let { batch_id = null, onSave = defaultOnSave } = $props();

    import UserSelector from '../components/autocomplete/UserSelector.svelte';

	let data = $state({});
	let initialResponsible = $state('');
	let error = $state('');
	let endpoint = $derived(batch_id === null ? 'batch' : `batch/${encodeURIComponent(batch_id)}`);

	const draft = formDraft(['experiment', batch_id], {
		load,
		capture: () => data.responsible_person,
		restore: person => { data.responsible_person = person; }
	});

	function commit(user){
		data.responsible_person = user.id;
	}

	function defaultOnSave(batch){
		console.log('saved',batch);
	}

	async function load(){
		if (batch_id === null) return;
		const resp = await get(endpoint);
		if (resp.ok) {
			data = await resp.json();
			initialResponsible = data.responsible_person;
		}
	}

	async function onsubmit(ev){
	    ev.preventDefault();
		error = '';
		try {
			const resp = await post(endpoint, data);
			const result = await resp.json();
			if (!resp.ok) {
				error = typeof result.detail === 'string' ? result.detail : 'Could not save experiment.';
				return;
			}
			await draft.clear();
			onSave(result);
		} catch {
			error = 'Could not save experiment.';
		}
	}

</script>

<style>
	form{
		display: grid;
		grid-template-columns: 1fr 1fr;
	}
	label{
		display: block;
	}
</style>

<h1>{batch_id === null ? 'Add experiment' : 'Edit experiment'}</h1>
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	<label>ID</label>
	<input type="text" bind:value={data.id} placeholder="Experiment ID" readonly={batch_id !== null}/>

	<label>Virus</label>
	<input type="text" bind:value={data.virus} placeholder="Virus" />

	<label>Responsible person</label>
	{#key initialResponsible}
	<UserSelector {commit} preset={initialResponsible} />
	{/key}

	<span />
	<button type="submit">
		{#if batch_id}
		Update experiment data
		{:else}
		Create new experiment
		{/if}
	</button>
</form>
{#if error}<p role="alert">{error}</p>{/if}

