<!--
	This form can be used to
	- either create a new USER
	- or edit an existing USER

	The behavior depends on the user_id property:

	If it is passed, the data of the existing user will be loaded and can be edited.
	If it is missing, the form will create a new user

-->
<script>
	import { formDraft } from '../lib/formDraft.svelte.js';
	import DraftActions from './DraftActions.svelte';
	import { get, post } from '../lib/api.svelte';
	import { logout, user }      from '../lib/user.svelte';

	let { user_id = null, onSave = defaultOnSave } = $props();

	let data = $state({});
	let current_user_changes_id = $derived(user_id == user.id && data.id != user_id)

	function defaultOnSave(user){
		console.log('saved',user);
	}

	async function load(){
		if (!user_id) return;
		const resp = await get(`user/${user_id}`);
		if (resp.ok) data = await resp.json();
	}

	function reset(ev){
		data.id = user_id;
	}

	const draft = formDraft(['user', user_id], { load });

	async function onsubmit(ev){
	    ev.preventDefault();
		const resp = await post(user_id ? `user/${user_id}` : 'user', data);
		if (resp.ok) {
			await draft.clear();
			if (current_user_changes_id) {
				logout();
				return;
			}
			onSave(await resp.json());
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
	.warn{
		grid-column-end: span 2
	}
</style>

{#if !user_id}
<h1>Add user</h1>
{/if}
<form use:draft.attach onsubmit={draft.submit(onsubmit)}>
	<label>ID (email)</label>
	<input type="email" bind:value={data.id} placeholder="Email address"/>
	{#if current_user_changes_id}
	<!-- id of current user altered -->
	<span class="warn">
		Saving a new email will sign you out!
		<button type="button" onclick={reset}>Reset email</button>
	</span>
	{/if}
	<label>Name</label>
	<input type="text" bind:value={data.name} placeholder="Name" />

	<span />
	<button type="submit">
		{#if user_id}
		Update user data
		{:else}
		Create new user
		{/if}
	</button>
</form>
{#if !draft.inOverlay}<DraftActions {draft} />{/if}

