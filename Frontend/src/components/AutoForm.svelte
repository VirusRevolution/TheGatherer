<script>
    // TODO: Extend to allow for multiple models

    import { get } from '../lib/api.svelte';
    import UserSelector from "./autocomplete/UserSelector.svelte";
    let { button = "Save", model_names, onSave = defaultOnSave, template = {}, title = null } = $props();
    let models = $state(null);
    let data = $state(template);

    function defaultOnSave(json){
        console.log('Form Input:', json);
    }

    const lowerFirst = str => str.charAt(0).toLowerCase() + str.slice(1);

    function lowerMap(json){
        return Object.fromEntries(Object.entries(json).map(([key, value]) => [lowerFirst(key), value]));
    }

    function typeOf(field){
        if (field.type === 'datetime') return 'datetime-local';
        if (field.type === 'str') return 'text';
        if (field.type === 'float') return 'number';
        console.warn('unknown type:', field.type, 'Please add corresponding type to function typeOf in AutoForm.svelte!');
        return 'text';
    }

    async function loadModel(){
        models = false;
        if (!Array.isArray(model_names)) model_names = [ model_names ];

        for (let model_name of model_names){
            const resp = await get(`model/${model_name}`);
            if (resp.ok) {
                if (!models) models = {};
                let json = await resp.json();
                for (let field of json) {
                    if (!data[model_name]) data[model_name] = {};
                    if (!data[model_name][field.name]) data[model_name][field.name] = null;
                }
                models[model_name] = json;
            }
        }
    }

    function onsubmit(ev){
        ev.preventDefault();
        ev.stopPropagation();
        onSave(lowerMap(data));
    }

    $effect(loadModel);
</script>

<style>
    form{
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 0.5rem;
    }
    label{
        display: block;
        text-align: right;
        text-transform: capitalize;
    }
    pre{
    	max-height: 200px;
    	overflow: auto;
    }
    h3 {
        grid-column-end: span 3;
    }
    div{
        text-align: left;
    }
</style>

{#if title}
<h2>{title}</h2>
{/if}
{#if models}
<form {onsubmit}>
    {#each Object.entries(models) as [name, fields]}
        {#if model_names.length > 1}
        <h3>{name}</h3>
        {/if}
        {#each fields.filter(f => f.form !== 'hidden') as field}
        <label>{field.name.replace('_', ' ')}</label>
        {#if field.form === "fixed"}
        <span>{data[name][field.name]}</span>
        {:else if field.type === 'UserId' && field.name != 'id'} <!-- when field.name is id and type is UserId, we are in the user form -->
        <UserSelector bind:user_id={data[name][field.name]}/>
        {:else if field.name === 'description'}
        <textarea bind:value={data[name][field.name]} />
        {:else}
        <input type={typeOf(field)} bind:value={data[name][field.name]} />
        {/if}
        <div>{field.unit?field.unit:''}{field.optional||field.form=== "fixed"?'':'*'}</div>
        {/each}
    {/each}
    <button type="submit">{button}</button>
</form>
{/if}

<pre>
    <code>
        {JSON.stringify({models,data}, null, 2)}
    </code>
</pre>
<!-- -->