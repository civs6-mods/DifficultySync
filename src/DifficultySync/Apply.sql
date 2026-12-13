-- Resolve the chosen options after the expansions and gameplay overhauls.
-- The original rows already encode the era, difficulty, placement and timing.
UPDATE MajorStartingUnits
SET AiOnly = 0
WHERE AiOnly = 1 AND MinDifficulty IS NOT NULL
  AND District = 'DISTRICT_CITY_CENTER'
  AND CASE
    WHEN Unit = 'UNIT_SETTLER' THEN 'SETTLER'
    WHEN Unit = 'UNIT_BUILDER' THEN 'BUILDER'
    WHEN Unit = 'UNIT_SCOUT' THEN 'SCOUT'
    WHEN Unit IN ('UNIT_WARRIOR','UNIT_SPEARMAN','UNIT_PIKEMAN','UNIT_PIKE_AND_SHOT',
                  'UNIT_MUSKETMAN','UNIT_RANGER','UNIT_INFANTRY','UNIT_AT_CREW') THEN 'TROOPS'
  END IN (SELECT Choice FROM DS_Choices);

-- Select only known bonuses. Never change a shared AI requirement in place.
CREATE TEMP TABLE DS_Targets AS
SELECT m.ModifierId, m.OwnerRequirementSetId AS Gate
FROM Modifiers m
JOIN RequirementSets s ON s.RequirementSetId = m.OwnerRequirementSetId
WHERE s.RequirementSetType = 'REQUIREMENTSET_TEST_ALL'
  AND EXISTS (SELECT 1 FROM RequirementSetRequirements r
              WHERE r.RequirementSetId = s.RequirementSetId AND r.RequirementId = 'REQUIRES_PLAYER_IS_AI')
  AND EXISTS (SELECT 1 FROM RequirementSetRequirements r
              WHERE r.RequirementSetId = s.RequirementSetId AND r.RequirementId <> 'REQUIRES_PLAYER_IS_AI')
  AND (
    EXISTS (SELECT 1 FROM DS_Choices c
            WHERE c.Choice IN ('PRODUCTION','GOLD','SCIENCE','CULTURE','FAITH')
              AND (m.ModifierId = 'HIGH_DIFFICULTY_' || c.Choice || '_SCALING'
                OR m.ModifierId GLOB 'HIGH_DIFFICULTY_YIELD_' || c.Choice || '_SCALING_AT_LEAST_ERA_*'))
    OR CASE
      WHEN m.ModifierId = 'HIGH_DIFFICULTY_COMBAT_SCALING' THEN 'STRENGTH'
      WHEN m.ModifierId = 'HIGH_DIFFICULTY_UNIT_XP_SCALING' THEN 'EXPERIENCE'
      WHEN m.ModifierId IN ('AT_LEAST_EMPEROR_DIFFICULTY_AI_EXTRA_AMENITY',
                            'AT_LEAST_DEITY_DIFFICULTY_AI_EXTRA_AMENITY') THEN 'AMENITIES'
      WHEN m.ModifierId IN ('AT_LEAST_EMPEROR_DIFFICULTY_AI_EXTRA_HOUSING',
                            'AT_LEAST_DEITY_DIFFICULTY_AI_EXTRA_HOUSING') THEN 'HOUSING'
      WHEN m.ModifierId IN ('AT_LEAST_DEITY_SETTLER_EMBARK','AT_LEAST_DEITY_BUILDER_EMBARK') THEN 'EMBARK'
      WHEN m.ModifierId IN ('AI_AT_LEAST_DEITY_DIFFICULTY_AUTO_THEME',
                            'AI_AT_LEAST_DEITY_DIFFICULTY_AUTO_THEME_WONDER') THEN 'THEME'
      WHEN m.ModifierId GLOB 'HD_DEITY_AI_FREE_STRATEGIC_RESOURCE_*' THEN 'RESOURCES'
      WHEN m.ModifierId GLOB 'HD_AI_*_GREAT_PERSON_CLASS_*'
           AND m.ModifierType = 'MODIFIER_SINGLE_CITY_ADJUST_GREAT_PERSON_POINT' THEN 'PEOPLE'
    END IN (SELECT Choice FROM DS_Choices)
  );

-- Both sides use the exact same modifier. Keep difficulty, resource visibility,
-- era conditions, combat preview and the scaling function supplied by the game.
INSERT INTO RequirementSets (RequirementSetId, RequirementSetType)
SELECT DISTINCT 'DS_SHARED_' || Gate, 'REQUIREMENTSET_TEST_ALL' FROM DS_Targets;
INSERT INTO RequirementSetRequirements (RequirementSetId, RequirementId)
SELECT 'DS_SHARED_' || RequirementSetId, RequirementId
FROM RequirementSetRequirements
WHERE RequirementSetId IN (SELECT Gate FROM DS_Targets)
  AND RequirementId <> 'REQUIRES_PLAYER_IS_AI';
UPDATE Modifiers SET OwnerRequirementSetId = 'DS_SHARED_' || OwnerRequirementSetId
WHERE ModifierId IN (SELECT ModifierId FROM DS_Targets);

-- The remaining differences are penalties on the human. Only detach the
-- matching major-civilization links. No change to policy cards or city-states.
DELETE FROM TraitModifiers
WHERE TraitType = 'TRAIT_LEADER_MAJOR_CIV'
  AND CASE
    WHEN ModifierId = 'BARBARIAN_CAMP_GOLD_SCALING' THEN 'CAMPS'
    WHEN ModifierId = 'HIGH_DIFFICULTY_HUMAN_MARTIAL_LAW' THEN 'LOYALTY'
    WHEN ModifierId IN ('AT_LEAST_IMMORTAL_HUMAN_CITY_MAINTENANCE',
                        'AT_LEAST_DEITY_HUMAN_CITY_MAINTENANCE') THEN 'UPKEEP'
  END IN (SELECT Choice FROM DS_Choices);

DROP TABLE DS_Targets;
DROP TABLE DS_Choices;
