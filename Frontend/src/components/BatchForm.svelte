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
		if (!batch_id) return;
		const resp = await get(`batch/${batch_id}`);
		if (resp.ok) data = await resp.json();
	}

	function reset(ev){
		data.id = batch_id;
	}

	async function onsubmit(ev){
	    ev.preventDefault();
		const resp = await post(batch_id ? `batch/${batch_id}` : 'batch', data);
		if (resp.ok) {
			const saved = await resp.json();
			await draft.clear();
			onSave(saved);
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

{#if !batch_id}
<h1>Add experiment</h1>
{/if}
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	<label>ID</label>
	<input type="text" bind:value={data.id} placeholder="Experiment ID"/>

	<label>Virus</label>
	<input type="text" bind:value={data.virus} placeholder="Virus" />

	<label>Responsible person</label>
	<UserSelector {commit} />

	<span />
	<button type="submit">
		{#if batch_id}
		Update experiment data
		{:else}
		Create new experiment
		{/if}
	</button>
</form>

