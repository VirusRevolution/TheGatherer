<!--
	This form can be used to
	- either create a new ALIQUOT
	- or edit an existing ALIQUOT

	The behavior depends on the aliquot_id property:

	If it is passed, the data of the existing ALIQUOT will be loaded and can be edited.
	If it is missing, the form will create a new ALIQUOT

-->
<script>
	import { onMount } from 'svelte';
	import { get, post } from '../lib/api.svelte';

	let { batch = null, aliquot_id = null, onSave = defaultOnSave } = $props();

    import UserSelector from '../components/autocomplete/UserSelector.svelte';

	let data = $state({ batch : batch.id });

	function commit(user){
		data.responsible_person = user.id;
	}

	function defaultOnSave(aliquot){
		console.log('saved',aliquot);
	}

	async function load(){
		if (!aliquot_id) return;
		const resp = await get(`aliquot/${aliquot_id}`);
		if (resp.ok) data = await resp.json();
	}

	function reset(ev){
		data.id = aliquot_id;
	}

	async function onsubmit(ev){
	    ev.preventDefault();
		const url = `batch/${batch.id}/aliquots` + (aliquot_id ? '/'+aliquot_id : '');
		const resp = await post(url, data);
		if (resp.ok) onSave(await resp.json());
	}

	onMount(load);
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

{#if !aliquot_id}
<h1>Add aliquot</h1>
{/if}
<form {onsubmit}>
	<label>Batch</label>
	<span>{data.batch}</span>

	<label>ID</label>
	<input type="text" bind:value={data.id} placeholder="Aliquot ID"/>

	<label>Responsible person</label>
	<UserSelector {commit}/>

	<span/>
	<button type="submit">
		{#if aliquot_id}
		Update aliquot data
		{:else}
		Create new aliquot
		{/if}
	</button>
</form>

