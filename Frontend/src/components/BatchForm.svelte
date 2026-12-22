<!--
	This form can be used to
	- either create a new BATCH
	- or edit an existing BATCH

	The behavior depends on the batch_id property:

	If it is passed, the data of the existing BATCH will be loaded and can be edited.
	If it is missing, the form will create a new BATCH

-->
<script>
	import { onMount } from 'svelte';
	import { get, post } from '../lib/api.svelte';

	let { batch_id = null, onSave = defaultOnSave } = $props();

	import AutoForm from './AutoForm.svelte';
    import UserSelector from './autocomplete/UserSelector.svelte';

	let data = $state({});

	function commit(user){
		data.responsible_person = user.id;
	}

	function defaultOnSave(batch){
		console.log('saved',batch);
	}

	async function load(){
	    let resp = await get(`model/Batch`);
		if (!batch_id) return;
		resp = await get(`batch/${batch_id}`);
		if (resp.ok) data = await resp.json();
	}

	async function submit(json){
		const resp = await post('batch', json);
		if (resp.ok) onSave(await resp.json());
	}

	function reset(ev){
		data.id = batch_id;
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

{#if !batch_id}
<h1>Add batch</h1>
{/if}

<AutoForm model_name="Batch" button="Create new batch" onSave={submit} />